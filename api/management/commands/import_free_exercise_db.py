import json
import re
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from api.models import Exercise


DATA_URL = "https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/dist/exercises.json"
IMAGE_BASE_URL = "https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/exercises/"

MUSCLE_TO_CATEGORY = {
    "chest": "chest",
    "lats": "back",
    "middle back": "back",
    "lower back": "back",
    "traps": "back",
    "shoulders": "shoulders",
    "biceps": "arms",
    "triceps": "arms",
    "forearms": "arms",
    "abdominals": "abs",
    "quadriceps": "legs",
    "hamstrings": "legs",
    "calves": "legs",
    "glutes": "legs",
    "adductors": "legs",
    "abductors": "legs",
}

CATEGORY_PRIORITY_TERMS = {
    "chest": ("bench", "push", "press", "fly", "dip", "cable"),
    "back": ("pull", "row", "lat", "chin", "deadlift", "pulldown"),
    "shoulders": ("press", "raise", "shoulder", "delt", "upright", "arnold"),
    "arms": ("curl", "triceps", "extension", "pushdown", "wrist", "forearm"),
    "abs": ("crunch", "raise", "plank", "twist", "sit-up", "knee"),
    "legs": ("squat", "lunge", "leg", "calf", "deadlift", "press"),
}

FINE_GROUPS = {
    "chest": {
        "category": "chest",
        "muscles": ("chest",),
        "terms": ("bench", "push", "press", "fly", "dip"),
    },
    "front-delts": {
        "category": "shoulders",
        "muscles": ("shoulders",),
        "terms": ("press", "front", "arnold", "overhead"),
        "exclude": ("rear", "lateral", "side"),
    },
    "side-delts": {
        "category": "shoulders",
        "muscles": ("shoulders",),
        "terms": ("lateral", "side", "upright"),
    },
    "rear-delts": {
        "category": "shoulders",
        "muscles": ("shoulders",),
        "terms": ("rear", "reverse", "face pull", "bent over"),
    },
    "biceps": {
        "category": "arms",
        "muscles": ("biceps",),
        "terms": ("curl", "biceps", "chin"),
    },
    "triceps": {
        "category": "arms",
        "muscles": ("triceps",),
        "terms": ("triceps", "extension", "pushdown", "dip"),
    },
    "forearms": {
        "category": "arms",
        "muscles": ("forearms",),
        "terms": ("wrist", "forearm", "grip"),
    },
    "abs": {
        "category": "abs",
        "muscles": ("abdominals",),
        "terms": ("crunch", "raise", "plank", "twist", "sit-up", "knee"),
    },
    "traps": {
        "category": "back",
        "muscles": ("traps",),
        "terms": ("shrug", "trap", "upright"),
    },
    "erectors": {
        "category": "back",
        "muscles": ("lower back",),
        "terms": ("hyperextension", "back extension", "good morning", "deadlift"),
    },
    "lats": {
        "category": "back",
        "muscles": ("lats", "middle back"),
        "terms": ("pull", "row", "lat", "chin", "pulldown"),
    },
    "glutes": {
        "category": "legs",
        "muscles": ("glutes",),
        "terms": ("glute", "hip", "bridge", "thrust"),
    },
    "thighs-front": {
        "category": "legs",
        "muscles": ("quadriceps", "adductors", "abductors"),
        "terms": ("squat", "lunge", "leg press", "extension"),
    },
    "thighs-back": {
        "category": "legs",
        "muscles": ("hamstrings",),
        "terms": ("curl", "romanian", "stiff", "deadlift"),
    },
    "calves": {
        "category": "legs",
        "muscles": ("calves",),
        "terms": ("calf", "calves"),
    },
}


class Command(BaseCommand):
    help = "Import public-domain exercises and images from yuhonas/free-exercise-db."

    def add_arguments(self, parser):
        parser.add_argument(
            "--limit-per-category",
            type=int,
            default=6,
            help="Number of new exercises to import for each local category.",
        )
        parser.add_argument(
            "--data-url",
            default=DATA_URL,
            help="URL for the combined free-exercise-db JSON file.",
        )
        parser.add_argument(
            "--skip-images",
            action="store_true",
            help="Import exercise text only and leave the image field empty.",
        )
        parser.add_argument(
            "--fine-muscles",
            action="store_true",
            help="Import a balanced set for fine-grained muscle filters.",
        )
        parser.add_argument(
            "--only-names",
            nargs="*",
            default=None,
            help="Import only the exercises with these exact source names.",
        )

    def handle(self, *args, **options):
        limit = options["limit_per_category"]
        if limit < 1:
            raise CommandError("--limit-per-category must be at least 1.")

        exercises = self.fetch_json(options["data_url"])
        if options["only_names"]:
            selected = self.select_named_exercises(exercises, options["only_names"])
        elif options["fine_muscles"]:
            selected = self.select_fine_muscle_exercises(exercises, limit)
        else:
            selected = self.select_exercises(exercises, limit)
        if not selected:
            raise CommandError("No matching exercises were found in the source data.")

        image_dir = Path(settings.MEDIA_ROOT) / "exercises" / "free_exercise_db"
        if not options["skip_images"]:
            image_dir.mkdir(parents=True, exist_ok=True)

        created_count = 0
        updated_count = 0
        image_count = 0

        with transaction.atomic():
            for exercise, category in selected:
                image_name = ""
                if not options["skip_images"] and exercise.get("images"):
                    image_name = self.download_first_image(exercise, image_dir)
                    if image_name:
                        image_count += 1

                obj, created = Exercise.objects.update_or_create(
                    name=exercise["name"],
                    defaults={
                        "description": self.format_description(exercise),
                        "key_points": self.format_key_points(exercise),
                        "category": category,
                        "standard_image": image_name,
                        "video": "",
                    },
                )
                if created:
                    created_count += 1
                else:
                    updated_count += 1

        total = created_count + updated_count
        self.stdout.write(
            self.style.SUCCESS(
                f"Imported {total} exercises: {created_count} created, "
                f"{updated_count} updated, {image_count} images saved."
            )
        )

    def fetch_json(self, url):
        try:
            request = Request(url, headers={"User-Agent": "GYM-WIKI-importer/1.0"})
            with urlopen(request, timeout=60) as response:
                return json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise CommandError(f"Could not download exercise data: {exc}") from exc

    def select_exercises(self, exercises, limit_per_category):
        existing_names = {
            self.normalize_name(name)
            for name in Exercise.objects.values_list("name", flat=True)
        }
        grouped = {category: [] for category in CATEGORY_PRIORITY_TERMS}

        for exercise in exercises:
            name = exercise.get("name", "").strip()
            if not name or len(name) > 100:
                continue
            if self.normalize_name(name) in existing_names:
                continue
            if not exercise.get("instructions") or not exercise.get("images"):
                continue

            category = self.map_category(exercise)
            if category not in grouped:
                continue

            grouped[category].append(exercise)

        selected = []
        for category, candidates in grouped.items():
            candidates.sort(key=lambda item: self.exercise_score(item, category), reverse=True)
            selected.extend((exercise, category) for exercise in candidates[:limit_per_category])
        return selected

    def select_named_exercises(self, exercises, names):
        requested = {self.normalize_name(name) for name in names if name}
        existing_names = {
            self.normalize_name(name)
            for name in Exercise.objects.values_list("name", flat=True)
        }
        selected = []

        for exercise in exercises:
            name = exercise.get("name", "").strip()
            normalized = self.normalize_name(name)
            if normalized not in requested or normalized in existing_names:
                continue
            if not exercise.get("instructions") or not exercise.get("images"):
                continue
            category = self.map_category(exercise)
            if category:
                selected.append((exercise, category))

        return selected

    def select_fine_muscle_exercises(self, exercises, limit_per_group):
        existing_names = {
            self.normalize_name(name)
            for name in Exercise.objects.values_list("name", flat=True)
        }
        grouped = {group_id: [] for group_id in FINE_GROUPS}

        for exercise in exercises:
            name = exercise.get("name", "").strip()
            if not name or len(name) > 100:
                continue
            if self.normalize_name(name) in existing_names:
                continue
            if not exercise.get("instructions") or not exercise.get("images"):
                continue

            for group_id, definition in FINE_GROUPS.items():
                if self.matches_fine_group(exercise, definition):
                    grouped[group_id].append(exercise)
                    break

        selected = []
        for group_id, candidates in grouped.items():
            definition = FINE_GROUPS[group_id]
            candidates.sort(
                key=lambda item: self.fine_group_score(item, definition),
                reverse=True,
            )
            selected.extend(
                (exercise, definition["category"])
                for exercise in candidates[:limit_per_group]
            )
        return selected

    def matches_fine_group(self, exercise, definition):
        muscles = {
            muscle.lower()
            for muscle in exercise.get("primaryMuscles", []) + exercise.get("secondaryMuscles", [])
        }
        name = exercise.get("name", "").lower()
        if any(term in name for term in definition.get("exclude", ())):
            return False
        if muscles.intersection(definition["muscles"]):
            return True
        return any(term in name for term in definition["terms"])

    def fine_group_score(self, exercise, definition):
        name = exercise.get("name", "").lower()
        primary_muscles = {muscle.lower() for muscle in exercise.get("primaryMuscles", [])}
        score = 0
        if primary_muscles.intersection(definition["muscles"]):
            score += 20
        for index, term in enumerate(definition["terms"]):
            if term in name:
                score += 18 - index
        if exercise.get("level") == "beginner":
            score += 2
        return score

    def map_category(self, exercise):
        muscles = exercise.get("primaryMuscles", []) + exercise.get("secondaryMuscles", [])
        for muscle in muscles:
            category = MUSCLE_TO_CATEGORY.get(str(muscle).lower())
            if category:
                return category
        return None

    def exercise_score(self, exercise, category):
        name = exercise.get("name", "").lower()
        equipment = (exercise.get("equipment") or "").lower()
        primary_muscles = {muscle.lower() for muscle in exercise.get("primaryMuscles", [])}

        score = 0
        for index, term in enumerate(CATEGORY_PRIORITY_TERMS.get(category, ())):
            if term in name:
                score += 20 - index
        if equipment in {"body only", "dumbbell", "barbell", "cable", "machine"}:
            score += 4
        if any(MUSCLE_TO_CATEGORY.get(muscle) == category for muscle in primary_muscles):
            score += 8
        if exercise.get("level") == "beginner":
            score += 3
        return score

    def download_first_image(self, exercise, image_dir):
        image_path = exercise["images"][0]
        suffix = Path(image_path).suffix or ".jpg"
        filename = f"{self.slugify(exercise['name'])}{suffix}"
        local_path = image_dir / filename

        if not local_path.exists():
            image_url = IMAGE_BASE_URL + quote(image_path.replace("\\", "/"))
            try:
                request = Request(image_url, headers={"User-Agent": "GYM-WIKI-importer/1.0"})
                with urlopen(request, timeout=45) as response:
                    local_path.write_bytes(response.read())
            except (HTTPError, URLError, TimeoutError) as exc:
                self.stderr.write(f"Image skipped for {exercise['name']}: {exc}")
                return ""

        return f"exercises/free_exercise_db/{filename}"

    def format_description(self, exercise):
        instructions = exercise.get("instructions") or []
        return "\n".join(
            f"{index}. {instruction.strip()}"
            for index, instruction in enumerate(instructions, start=1)
            if instruction and instruction.strip()
        )

    def format_key_points(self, exercise):
        primary = ", ".join(exercise.get("primaryMuscles") or [])
        secondary = ", ".join(exercise.get("secondaryMuscles") or []) or "none"
        equipment = exercise.get("equipment") or "none"
        level = exercise.get("level") or "unknown"
        mechanic = exercise.get("mechanic") or "unknown"

        return "\n".join(
            [
                f"Primary muscles: {primary}",
                f"Secondary muscles: {secondary}",
                f"Equipment: {equipment}",
                f"Level: {level}",
                f"Mechanic: {mechanic}",
                "Keep the movement controlled and stop if pain appears.",
            ]
        )

    def normalize_name(self, name):
        return re.sub(r"[^a-z0-9]+", "", name.lower())

    def slugify(self, value):
        value = re.sub(r"[^a-zA-Z0-9]+", "-", value).strip("-").lower()
        return value or "exercise"
