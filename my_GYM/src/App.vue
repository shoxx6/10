<template>
  <div class="gym-shell">
    <header class="app-header">
      <div class="brand-mark">
        <h1>GYM WIKI</h1>
      </div>

      <nav class="main-nav" aria-label="Primary">
        <button
          type="button"
          :class="{ active: currentView === 'library' }"
          @click="setView('library')"
        >
          {{ t('navLibrary') }}
        </button>
        <button
          type="button"
          :class="{ active: currentView === 'correction' }"
          @click="setView('correction')"
        >
          {{ t('navCorrection') }}
        </button>
        <button
          type="button"
          :class="{ active: currentView === 'plans' }"
          @click="setView('plans')"
        >
          {{ t('navPlans') }}
        </button>
        <button
          type="button"
          :class="{ active: currentView === 'logs' }"
          @click="setView('logs')"
        >
          {{ t('navLogs') }}
        </button>
        <button
          type="button"
          :class="{ active: currentView === 'tools' }"
          @click="setView('tools')"
        >
          {{ t('navTools') }}
        </button>
      </nav>

      <div class="header-tools">
        <label class="search-box">
          <span>{{ t('search') }}</span>
          <input v-model.trim="searchTerm" type="search" :placeholder="t('searchPlaceholder')" />
        </label>
        <div class="language-picker">
          <button
            class="language-trigger"
            type="button"
            :aria-expanded="isLanguageMenuOpen"
            @click="isLanguageMenuOpen = !isLanguageMenuOpen"
          >
            <img class="flag-image" :src="currentLanguageOption.flagSrc" :alt="currentLanguageOption.label" />
            <strong>{{ currentLanguageOption.short }}</strong>
            <span class="chevron">⌄</span>
          </button>
          <div v-if="isLanguageMenuOpen" class="language-menu">
            <button
              v-for="language in languageOptions"
              :key="language.id"
              type="button"
              :class="{ active: currentLanguage === language.id }"
              @click="setLanguage(language.id)"
            >
              <img class="flag-image" :src="language.flagSrc" :alt="language.label" />
              {{ language.label }}
            </button>
          </div>
        </div>
      </div>
    </header>

    <main v-if="currentView === 'library' && selectedExercise" class="detail-workspace">
      <section class="exercise-detail">
        <button class="back-action" type="button" @click="closeDetail">{{ t('backToLibrary') }}</button>

        <div class="detail-titlebar">
          <div>
            <span class="level-pill">{{ detailGroupLabel }}</span>
            <h2>{{ localizedExerciseName(selectedExercise) }}</h2>
          </div>
          <button
            class="wrongbook-action"
            type="button"
            :class="{ danger: isInWrongBook(selectedExercise.id) }"
            @click="toggleWrongBook(selectedExercise)"
          >
            {{ isInWrongBook(selectedExercise.id) ? t('removeWrongBook') : t('addWrongBook') }}
          </button>
        </div>

        <div class="detail-media-shell">
          <video
            v-if="selectedExercise.video"
            :src="fixUrl(selectedExercise.video)"
            :poster="selectedExercise.standard_image ? fixUrl(selectedExercise.standard_image) : undefined"
            controls
            autoplay
            loop
            playsinline
          ></video>
          <img
            v-else-if="selectedExercise.standard_image"
            :src="fixUrl(selectedExercise.standard_image)"
            :alt="localizedExerciseName(selectedExercise)"
          />
          <div v-else class="media-placeholder large">{{ detailGroupLabel }}</div>
        </div>

        <section class="detail-block steps-block">
          <h3>{{ t('steps') }}</h3>
          <ol class="step-list">
            <li v-for="(step, index) in splitText(localizedExerciseDescription(selectedExercise))" :key="index">
              <span>{{ index + 1 }}</span>
              <p>{{ step }}</p>
            </li>
          </ol>
        </section>

        <section class="detail-block">
          <h3>{{ t('keyPoints') }}</h3>
          <ul class="point-list">
            <li v-for="(point, index) in splitText(localizedExerciseKeyPoints(selectedExercise))" :key="index">
              {{ point }}
            </li>
          </ul>
        </section>

        <section class="detail-block self-check-block">
          <div class="self-check-head">
            <div>
              <span class="section-label">{{ t('selfCheckKicker') }}</span>
              <h3>{{ t('selfCheckTitle') }}</h3>
              <p>{{ t('selfCheckSubtitle') }}</p>
            </div>
            <button class="ghost-action" type="button" @click="resetSelfCheck">{{ t('resetSelfCheck') }}</button>
          </div>

          <div class="self-check-list">
            <article v-for="(question, index) in localizedSelfCheckQuestions" :key="question.id">
              <span class="self-check-index">{{ index + 1 }}</span>
              <p>{{ question.label }}</p>
              <div class="self-check-actions">
                <button
                  v-for="answer in selfCheckAnswerOptions"
                  :key="answer.id"
                  type="button"
                  :class="{ active: selfCheckAnswers[question.id] === answer.id }"
                  @click="setSelfCheckAnswer(question.id, answer.id)"
                >
                  {{ answer.label }}
                </button>
              </div>
            </article>
          </div>

          <div
            v-if="selfCheckAnsweredCount"
            class="self-check-result"
            :class="{ warning: selfCheckHasIssue, success: selfCheckCompleted && !selfCheckHasIssue }"
          >
            <div>
              <span>{{ t('selfCheckProgress', { answered: selfCheckAnsweredCount, total: localizedSelfCheckQuestions.length }) }}</span>
              <strong>{{ selfCheckResultTitle }}</strong>
              <p>{{ selfCheckResultMessage }}</p>
            </div>
            <button
              v-if="selfCheckHasIssue"
              type="button"
              @click="applySelfCheckToWrongBook"
            >
              {{ isInWrongBook(selectedExercise.id) ? t('updateWrongBookFromSelfCheck') : t('addWrongBookFromSelfCheck') }}
            </button>
          </div>
        </section>
      </section>

      <aside class="right-rail detail-rail">
        <div class="rail-toolbar">
          <div>
            <span class="section-label">{{ t('target') }}</span>
            <h2>{{ detailGroupLabel }}</h2>
          </div>
          <button class="ghost-action" type="button" @click="selectFilter('all')">{{ t('all') }}</button>
        </div>

        <div class="map-stage compact" :style="{ '--active-color': activeMeta.color }">
          <div class="interactive-body-map">
            <div class="body-map-view">
              <span class="body-map-label">{{ t('frontView') }}</span>
              <div ref="frontBodyMap" class="body-chart-host"></div>
            </div>
            <div class="body-map-view">
              <span class="body-map-label">{{ t('backView') }}</span>
              <div ref="backBodyMap" class="body-chart-host"></div>
            </div>
          </div>
        </div>

        <div class="detail-tags">
          <span v-for="group in detailGroups" :key="group.id" :style="{ '--tag-color': group.color }">
            {{ group.label }}
          </span>
        </div>

        <div class="wrongbook-note">
          <div class="wrongbook-controls">
            <label>
              <span>{{ t('wrongReason') }}</span>
              <select v-model="wrongBookReason">
                <option v-for="option in localizedWrongReasons" :key="option.id" :value="option.id">
                  {{ option.label }}
                </option>
              </select>
            </label>
            <label>
              <span>{{ t('masteryStatus') }}</span>
              <select v-model="wrongBookStatus">
                <option v-for="option in localizedMasteryStatuses" :key="option.id" :value="option.id">
                  {{ option.label }}
                </option>
              </select>
            </label>
          </div>
          <textarea
            v-model.trim="wrongBookNote"
            rows="3"
            :placeholder="t('wrongBookPlaceholder')"
          ></textarea>
          <div v-if="activeWrongBookRecord" class="wrongbook-stats">
            <span>{{ t('errorCount') }} {{ activeWrongBookRecord.error_count || 0 }}</span>
            <span>{{ t('successStreak') }} {{ activeWrongBookRecord.success_streak || 0 }}</span>
          </div>
          <button
            v-if="isInWrongBook(selectedExercise.id)"
            class="save-wrongbook"
            type="button"
            @click="updateWrongBookRecord(selectedExercise)"
          >
            {{ t('saveWrongBook') }}
          </button>
        </div>
      </aside>
    </main>

    <main v-else-if="currentView === 'library'" class="workspace">
      <section class="library-panel" aria-labelledby="library-title">
        <div class="library-titlebar">
          <div>
            <span class="section-label">{{ t('exerciseLibrary') }}</span>
            <h2 id="library-title">{{ libraryTitle }}</h2>
          </div>
          <button
            class="wrongbook-toggle"
            type="button"
            :class="{ active: currentFilter === 'wrongbook' }"
            @click="selectFilter('wrongbook')"
          >
            {{ t('wrongBook') }}
            <strong>{{ wrongBookIds.length }}</strong>
          </button>
        </div>

        <div class="result-toolbar">
          <span>{{ t('exerciseCount', { count: displayedExercises.length }) }}</span>
          <span v-if="searchTerm">{{ t('searchingFor', { keyword: searchTerm }) }}</span>
        </div>

        <div v-if="displayedExercises.length" class="exercise-list">
          <article
            v-for="exercise in displayedExercises"
            :key="exercise.id"
            class="exercise-card"
            role="button"
            tabindex="0"
            @click="openDetail(exercise)"
            @keyup.enter="openDetail(exercise)"
          >
            <div class="exercise-media" @mouseenter="playPreview" @mouseleave="pausePreview">
              <video
                v-if="exercise.video"
                :src="fixUrl(exercise.video)"
                :poster="exercise.standard_image ? fixUrl(exercise.standard_image) : undefined"
                muted
                loop
                playsinline
                preload="metadata"
              ></video>
              <img
                v-else-if="exercise.standard_image"
                :src="fixUrl(exercise.standard_image)"
                :alt="localizedExerciseName(exercise)"
              />
              <div v-else class="media-placeholder">{{ primaryGroupLabel(exercise) }}</div>
              <span class="category-pill" :style="{ '--pill-color': primaryGroupColor(exercise) }">
                {{ primaryGroupLabel(exercise) }}
              </span>
            </div>
            <div class="exercise-copy">
              <div>
                <h3>{{ localizedExerciseName(exercise) }}</h3>
                <p>{{ firstInstruction(exercise) }}</p>
              </div>
              <span class="detail-link">{{ t('details') }}</span>
            </div>
          </article>
        </div>

        <div v-else class="empty-state">
          <h3>{{ emptyTitle }}</h3>
          <p>{{ emptyMessage }}</p>
        </div>
      </section>

      <aside class="right-rail" aria-labelledby="body-map-title">
        <div class="rail-toolbar">
          <div>
            <span class="section-label">{{ t('muscleMap') }}</span>
            <h2 id="body-map-title">{{ activeMeta.label }}</h2>
          </div>
          <button class="ghost-action" type="button" @click="selectFilter('all')">{{ t('all') }}</button>
        </div>

        <div class="map-stage" :style="{ '--active-color': activeMeta.color }">
          <div class="interactive-body-map">
            <div class="body-map-view">
              <span class="body-map-label">{{ t('frontView') }}</span>
              <div ref="frontBodyMap" class="body-chart-host"></div>
            </div>
            <div class="body-map-view">
              <span class="body-map-label">{{ t('backView') }}</span>
              <div ref="backBodyMap" class="body-chart-host"></div>
            </div>
          </div>
        </div>

        <div class="filter-groups">
          <section>
            <h3>{{ t('front') }}</h3>
            <button
              v-for="filter in frontFilters"
              :key="filter.id"
              type="button"
              class="filter-row"
              :class="{ active: currentFilter === filter.id }"
              :style="{ '--filter-color': filter.color }"
              @click="selectFilter(filter.id)"
            >
              <span></span>
              {{ filterLabel(filter.id) }}
              <strong>{{ countByFilter(filter.id) }}</strong>
            </button>
          </section>

          <section>
            <h3>{{ t('back') }}</h3>
            <button
              v-for="filter in backFilters"
              :key="filter.id"
              type="button"
              class="filter-row"
              :class="{ active: currentFilter === filter.id }"
              :style="{ '--filter-color': filter.color }"
              @click="selectFilter(filter.id)"
            >
              <span></span>
              {{ filterLabel(filter.id) }}
              <strong>{{ countByFilter(filter.id) }}</strong>
            </button>
          </section>
        </div>
      </aside>
    </main>

    <main v-else-if="currentView === 'correction'" class="correction-workspace">
      <section class="correction-hero">
        <div>
          <span class="section-label">{{ t('correctionHeroKicker') }}</span>
          <h2>{{ t('correctionHeroTitle') }}</h2>
          <p>{{ t('correctionHeroSubtitle') }}</p>
        </div>
        <div class="correction-hero-stats">
          <article>
            <span>{{ t('wrongTotal') }}</span>
            <strong>{{ wrongBookSummary.total }}</strong>
          </article>
          <article>
            <span>{{ t('unfixedCount') }}</span>
            <strong>{{ wrongBookSummary.unfixed }}</strong>
          </article>
          <article>
            <span>{{ t('practicingCount') }}</span>
            <strong>{{ wrongBookSummary.practicing }}</strong>
          </article>
          <article>
            <span>{{ t('masteredCount') }}</span>
            <strong>{{ wrongBookSummary.mastered }}</strong>
          </article>
        </div>
      </section>

      <section class="correction-grid">
        <article class="correction-panel">
          <div class="correction-section-head">
            <div>
              <span class="section-label">{{ t('reasonStats') }}</span>
              <h3>{{ t('reasonStatsTitle') }}</h3>
            </div>
            <small>{{ t('reasonStatsSubtitle') }}</small>
          </div>
          <div class="reason-chart">
            <div v-for="item in wrongReasonStats" :key="item.id" class="reason-row">
              <div class="reason-row-head">
                <span>{{ item.label }}</span>
                <strong>{{ item.count }}</strong>
              </div>
              <div class="reason-track">
                <span :style="{ width: reasonBarWidth(item.count) }"></span>
              </div>
            </div>
          </div>
        </article>

        <article class="correction-panel">
          <div class="correction-section-head">
            <div>
              <span class="section-label">{{ t('correctionSuggestions') }}</span>
              <h3>{{ t('suggestionTemplates') }}</h3>
            </div>
            <small>{{ t('suggestionTemplatesSubtitle') }}</small>
          </div>
          <div class="suggestion-template-list">
            <article v-for="template in correctionSuggestionTemplates" :key="template.id">
              <strong>{{ template.label }}</strong>
              <p>{{ template.text }}</p>
            </article>
          </div>
        </article>
      </section>

      <section class="correction-panel correction-list-panel">
        <div class="correction-section-head">
          <div>
            <span class="section-label">{{ t('wrongBook') }}</span>
            <h3>{{ t('correctionCardsTitle') }}</h3>
          </div>
          <button class="ghost-action" type="button" @click="setView('library')">{{ t('backToLibrary') }}</button>
        </div>

        <div v-if="wrongBookRecordsDetailed.length" class="correction-card-list">
          <article v-for="record in wrongBookRecordsDetailed" :key="record.id || record.exercise_id" class="correction-card">
            <div class="correction-card-media">
              <img
                v-if="record.exercise && record.exercise.standard_image"
                :src="fixUrl(record.exercise.standard_image)"
                :alt="localizedExerciseName(record.exercise)"
              />
              <div v-else class="media-placeholder">{{ record.reasonLabel }}</div>
            </div>
            <div class="correction-card-copy">
              <div class="correction-badges">
                <span>{{ record.reasonLabel }}</span>
                <span>{{ record.statusLabel }}</span>
              </div>
              <h3>{{ record.exercise ? localizedExerciseName(record.exercise) : t('action') }}</h3>
              <p>{{ record.exercise ? firstInstruction(record.exercise) : t('noExerciseText') }}</p>
              <div class="correction-metrics">
                <span>{{ t('errorCount') }} <strong>{{ record.error_count || 0 }}</strong></span>
                <span>{{ t('reviewCount') }} <strong>{{ record.review_count || 0 }}</strong></span>
                <span>{{ t('successStreak') }} <strong>{{ record.success_streak || 0 }}</strong></span>
              </div>
              <div class="suggestion-box">
                <span>{{ t('correctionSuggestion') }}</span>
                <p>{{ record.suggestion }}</p>
              </div>
            </div>
            <button
              class="detail-link-button"
              type="button"
              :disabled="!record.exercise"
              @click="openCorrectionExercise(record.exercise)"
            >
              {{ t('viewExercise') }}
            </button>
          </article>
        </div>

        <div v-else class="empty-state compact">
          <h3>{{ t('noCorrectionTitle') }}</h3>
          <p>{{ t('noCorrectionMessage') }}</p>
        </div>
      </section>
    </main>


    <main v-else-if="currentView === 'plans'" class="plan-workspace">
      <section class="plan-panel">
        <div class="plan-hero">
          <div>
            <span class="section-label">{{ t('planHeroKicker') }}</span>
            <h2>{{ t('planHeroTitle') }}</h2>
            <p>{{ t('planHeroSubtitle') }}</p>
          </div>
          <div class="today-card" v-if="todayPlanDay">
            <span>{{ t('todayWorkout') }}</span>
            <strong>{{ todayPlanDay.title }}</strong>
            <small>
              {{ todayPlanDay.rest ? t('recoveryStretch') : t('exerciseUnit', { count: todayPlanDay.exercises.length }) }}
            </small>
          </div>
        </div>

        <div class="plan-builder">
          <label>
            <span>{{ t('planGoal') }}</span>
            <select v-model="planForm.goal">
              <option v-for="goal in localizedPlanGoals" :key="goal.id" :value="goal.id">
                {{ goal.label }} · {{ goal.description }}
              </option>
            </select>
          </label>
          <label>
            <span>{{ t('weeklyFrequency') }}</span>
            <select v-model.number="planForm.frequency">
              <option v-for="option in localizedPlanFrequencies" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <button type="button" @click="resetPlanProgress">{{ t('resetCompletion') }}</button>
        </div>

        <div class="plan-summary-grid">
          <article>
            <span>{{ t('planType') }}</span>
            <strong>{{ currentPlanGoal.label }}</strong>
            <small>{{ currentPlanGoal.description }}</small>
          </article>
          <article>
            <span>{{ t('trainingDays') }}</span>
            <strong>{{ t('daysPerWeek', { count: currentPlanFrequency.value }) }}</strong>
            <small>{{ t('activeRecoveryOtherDays') }}</small>
          </article>
          <article>
            <span>{{ t('weeklyExerciseCount') }}</span>
            <strong>{{ planWeeklyTotal }}</strong>
            <small>{{ t('matchedFromLibrary') }}</small>
          </article>
          <article>
            <span>{{ t('completionProgress') }}</span>
            <strong>{{ planCompletedTotal }} / {{ planWeeklyTotal }}</strong>
            <small>{{ t('savedLocally') }}</small>
          </article>
        </div>

        <div class="week-strip" role="tablist" aria-label="Weekly workout days">
          <button
            v-for="(day, index) in generatedPlan"
            :key="day.id"
            type="button"
            :class="{ active: activePlanDayIndex === index, rest: day.rest }"
            @click="setActivePlanDay(index)"
          >
            <span>{{ day.weekday }}</span>
            <strong>{{ day.title }}</strong>
            <small v-if="day.rest">{{ t('rest') }}</small>
            <small v-else>{{ completedCountForDay(day) }}/{{ day.exercises.length }}</small>
          </button>
        </div>

        <section v-if="activePlanDay" class="day-detail-card">
          <div class="day-detail-head">
            <div>
              <span class="section-label">{{ activePlanDay.weekday }}</span>
              <h3>{{ activePlanDay.title }}</h3>
              <p>{{ activePlanDay.note }}</p>
            </div>
            <div class="day-progress" :style="{ '--progress': activePlanProgress + '%' }">
              <strong>{{ activePlanProgress }}%</strong>
              <span>{{ t('completed') }}</span>
            </div>
          </div>

          <div v-if="activePlanDay.rest" class="rest-card">
            <h4>{{ t('activeRecoveryTipsTitle') }}</h4>
            <p>{{ t('activeRecoveryTips') }}</p>
          </div>

          <div v-else-if="activePlanDay.exercises.length" class="plan-exercise-list">
            <article
              v-for="item in activePlanDay.exercises"
              :key="item.key"
              class="plan-exercise-card"
              :class="{ done: isPlanExerciseDone(activePlanDay, item) }"
            >
              <button
                class="complete-toggle"
                type="button"
                :aria-pressed="isPlanExerciseDone(activePlanDay, item)"
                @click="togglePlanExercise(activePlanDay, item)"
              >
                {{ isPlanExerciseDone(activePlanDay, item) ? '✓' : '' }}
              </button>
              <div class="plan-exercise-media">
                <img
                  v-if="item.exercise.standard_image"
                  :src="fixUrl(item.exercise.standard_image)"
                  :alt="localizedExerciseName(item.exercise)"
                />
                <div v-else class="media-placeholder">{{ primaryGroupLabel(item.exercise) }}</div>
              </div>
              <div class="plan-exercise-copy">
                <span>{{ item.focusLabel }}</span>
                <h4>{{ localizedExerciseName(item.exercise) }}</h4>
                <p>{{ firstInstruction(item.exercise) }}</p>
                <div class="set-row">
                  <strong>{{ t('setsByReps', { sets: item.sets, reps: item.reps }) }}</strong>
                  <small>{{ item.rest }}</small>
                </div>
                <div v-if="isPlanExerciseDone(activePlanDay, item) && wrongBookRecordForExercise(item.exercise.id)" class="mistake-review">
                  <div>
                    <strong>{{ t('wrongReviewTitle') }}</strong>
                    <span>
                      {{ wrongReasonLabel(wrongBookRecordForExercise(item.exercise.id).error_category) }}
                      · {{ masteryStatusLabel(wrongBookRecordForExercise(item.exercise.id).mastery_status) }}
                    </span>
                  </div>
                  <div class="review-actions">
                    <button type="button" @click="reviewWrongBook(item.exercise, 'fixed')">{{ t('fixedThisTime') }}</button>
                    <button type="button" @click="reviewWrongBook(item.exercise, 'wrong')">{{ t('stillWrong') }}</button>
                  </div>
                </div>
              </div>
              <button class="detail-link-button" type="button" @click="openPlanExercise(item.exercise)">
                {{ t('viewExercise') }}
              </button>
            </article>
          </div>

          <div v-else class="empty-state compact">
            <h3>{{ t('planEmptyTitle') }}</h3>
            <p>{{ t('planEmptyMessage') }}</p>
          </div>
        </section>
      </section>
    </main>

    <main v-else-if="currentView === 'logs'" class="log-workspace">
      <section class="log-panel">
        <div class="log-hero">
          <div>
            <span class="section-label">{{ t('logHeroKicker') }}</span>
            <h2>{{ t('logHeroTitle') }}</h2>
            <p>{{ t('logHeroSubtitle') }}</p>
          </div>
          <div class="log-hero-stats">
            <article>
              <span>{{ t('thisMonth') }}</span>
              <strong>{{ trainingMonthSummary.workout_days || 0 }}</strong>
              <small>{{ t('workoutDays') }}</small>
            </article>
            <article>
              <span>{{ t('streak') }}</span>
              <strong>{{ trainingMonthSummary.streak || 0 }}</strong>
              <small>{{ t('days') }}</small>
            </article>
          </div>
        </div>

        <div class="log-layout">
          <section class="calendar-card">
            <div class="calendar-head">
              <button type="button" @click="shiftTrainingMonth(-1)">‹</button>
              <strong>{{ currentMonthLabel }}</strong>
              <button type="button" @click="shiftTrainingMonth(1)">›</button>
            </div>
            <div class="calendar-weekdays">
              <span v-for="day in weekLabels" :key="day">{{ day }}</span>
            </div>
            <div class="calendar-grid">
              <button
                v-for="day in calendarDays"
                :key="day.key"
                type="button"
                :class="{ muted: !day.inMonth, active: selectedLogDate === day.date, trained: day.log }"
                @click="selectCalendarDay(day.date)"
              >
                <span>{{ day.day }}</span>
                <strong v-if="day.log">{{ day.log.completed_count }}</strong>
              </button>
            </div>
          </section>

          <section class="log-detail-card">
            <div class="log-detail-head">
              <div>
                <span class="section-label">{{ selectedLogDate }}</span>
                <h3>{{ selectedLogTitle }}</h3>
              </div>
              <strong v-if="selectedTrainingLog">
                {{ selectedTrainingLog.completed_count }} / {{ selectedTrainingLog.total_count || selectedTrainingLog.completed_count }}
              </strong>
            </div>

            <div v-if="selectedLogItems.length" class="log-item-list">
              <article v-for="item in selectedLogItems" :key="item.id || item.exercise_key">
                <div class="log-item-media">
                  <img v-if="item.image" :src="fixUrl(item.image)" :alt="item.exercise_name" />
                  <div v-else class="media-placeholder">{{ item.localizedFocusLabel }}</div>
                </div>
                <div>
                  <span>{{ item.localizedFocusLabel }}</span>
                  <h4>{{ item.exercise_name }}</h4>
                  <p>{{ t('setsByReps', { sets: item.sets, reps: item.displayReps }) }} · {{ item.displayRest }}</p>
                </div>
              </article>
            </div>

            <div v-else class="empty-log-day">
              <h4>{{ t('emptyLogDayTitle') }}</h4>
              <p>{{ t('emptyLogDayMessage') }}</p>
            </div>
          </section>
        </div>

        <section class="progress-card">
          <div class="progress-head">
            <div>
              <span class="section-label">{{ t('progressTrend') }}</span>
              <h3>{{ t('lastFourWeeks') }}</h3>
            </div>
            <div class="progress-summary">
              <span>{{ t('completedTotal') }}</span>
              <strong>{{ trainingLogStatsSummary.completed_total || 0 }}</strong>
            </div>
          </div>
          <div class="trend-chart" :style="{ '--max-count': statsMax }">
            <div v-for="point in trainingLogStats" :key="point.date" :title="`${point.date}: ${point.completed_count}`">
              <span :style="{ height: trendBarHeight(point.completed_count) }"></span>
            </div>
          </div>
        </section>
      </section>
    </main>

    <main v-else-if="currentView === 'tools'" class="tools-workspace">
      <section class="tools-panel">
        <div class="tools-hero">
          <span class="section-label">Tools</span>
          <h2>{{ activeToolMeta.title }}</h2>
          <p>{{ activeToolMeta.subtitle }}</p>
        </div>

        <div class="tool-tabs" role="tablist" aria-label="Fitness tools">
          <button
            v-for="tool in localizedTools"
            :key="tool.id"
            type="button"
            :class="{ active: activeTool === tool.id }"
            @click="activeTool = tool.id"
          >
            {{ tool.label }}
          </button>
        </div>

        <section v-if="activeTool === 'calories'" class="tool-surface">
          <div class="tool-grid two">
            <div class="tool-card">
              <h3>{{ t('basicInfo') }}</h3>
              <div class="segmented-control">
                <button type="button" :class="{ active: calorieForm.gender === 'male' }" @click="calorieForm.gender = 'male'">{{ t('male') }}</button>
                <button type="button" :class="{ active: calorieForm.gender === 'female' }" @click="calorieForm.gender = 'female'">{{ t('female') }}</button>
              </div>
              <div class="segmented-control">
                <button type="button" :class="{ active: calorieForm.units === 'metric' }" @click="calorieForm.units = 'metric'">Metric</button>
                <button type="button" :class="{ active: calorieForm.units === 'imperial' }" @click="calorieForm.units = 'imperial'">Imperial</button>
              </div>
              <div class="form-grid three">
                <label>
                  <span>{{ t('age') }}</span>
                  <input v-model.number="calorieForm.age" type="number" min="13" max="99" />
                </label>
                <label>
                  <span>{{ t('height') }}</span>
                  <input v-model.number="calorieForm.height" type="number" min="1" />
                  <em>{{ calorieForm.units === 'metric' ? 'cm' : 'in' }}</em>
                </label>
                <label>
                  <span>{{ t('weight') }}</span>
                  <input v-model.number="calorieForm.weight" type="number" min="1" />
                  <em>{{ calorieForm.units === 'metric' ? 'kg' : 'lb' }}</em>
                </label>
              </div>
              <div class="form-grid two">
                <label>
                  <span>{{ t('activityLevel') }}</span>
                  <select v-model.number="calorieForm.activity">
                    <option :value="1.2">{{ t('activitySedentary') }}</option>
                    <option :value="1.375">{{ t('activityLight') }}</option>
                    <option :value="1.55">{{ t('activityModerate') }}</option>
                    <option :value="1.725">{{ t('activityHigh') }}</option>
                    <option :value="1.9">{{ t('activityAthlete') }}</option>
                  </select>
                </label>
                <label>
                  <span>{{ t('goal') }}</span>
                  <select v-model.number="calorieForm.goal">
                    <option :value="-500">{{ t('goalFatLoss') }}</option>
                    <option :value="0">{{ t('goalMaintain') }}</option>
                    <option :value="300">{{ t('goalLeanGain') }}</option>
                    <option :value="500">{{ t('goalFastGain') }}</option>
                  </select>
                </label>
              </div>
            </div>
            <div class="result-card">
              <h3>{{ t('dailyCaloriesSuggestion') }}</h3>
              <strong>{{ calorieResult.target }}</strong>
              <span>kcal / day</span>
              <dl>
                <div><dt>BMR</dt><dd>{{ calorieResult.bmr }} kcal</dd></div>
                <div><dt>TDEE</dt><dd>{{ calorieResult.tdee }} kcal</dd></div>
                <div><dt>{{ t('goalAdjustment') }}</dt><dd>{{ calorieForm.goal > 0 ? '+' : '' }}{{ calorieForm.goal }} kcal</dd></div>
              </dl>
            </div>
          </div>
        </section>

        <section v-else-if="activeTool === 'macros'" class="tool-surface">
          <div class="tool-grid three">
            <div class="tool-card">
              <h3>{{ t('macroDistribution') }}</h3>
              <label v-for="plan in localizedMacroPlans" :key="plan.id" class="radio-row">
                <input v-model="macroForm.plan" type="radio" :value="plan.id" />
                <span>{{ plan.label }} ({{ plan.carbs }}/{{ plan.protein }}/{{ plan.fat }})</span>
              </label>
            </div>
            <div class="tool-card">
              <h3>{{ t('dailyCalories') }}</h3>
              <label>
                <span>Calories</span>
                <input v-model.number="macroForm.calories" type="number" min="800" />
                <em>kcal</em>
              </label>
              <label>
                <span>{{ t('mealsPerDay') }}</span>
                <input v-model.number="macroForm.meals" type="number" min="1" max="8" />
                <em>{{ t('perDayUnit') }}</em>
              </label>
            </div>
            <div class="tool-card macro-breakdown">
              <h3>{{ t('macroBreakdown') }}</h3>
              <div><span>{{ t('carbs') }}</span><strong>{{ selectedMacroPlan.carbs }}%</strong></div>
              <div><span>{{ t('protein') }}</span><strong>{{ selectedMacroPlan.protein }}%</strong></div>
              <div><span>{{ t('fat') }}</span><strong>{{ selectedMacroPlan.fat }}%</strong></div>
            </div>
          </div>
          <div class="macro-result">
            <div><span>{{ t('carbs') }}</span><strong>{{ macroResult.carbs }}g</strong><small>{{ t('perMeal') }}</small></div>
            <div><span>{{ t('protein') }}</span><strong>{{ macroResult.protein }}g</strong><small>{{ t('perMeal') }}</small></div>
            <div><span>{{ t('fat') }}</span><strong>{{ macroResult.fat }}g</strong><small>{{ t('perMeal') }}</small></div>
          </div>
        </section>

        <section v-else class="tool-surface">
          <div class="tool-grid two">
            <div class="tool-card">
              <h3>{{ t('liftingPerformance') }}</h3>
              <div class="segmented-control">
                <button type="button" :class="{ active: oneRmForm.units === 'kg' }" @click="oneRmForm.units = 'kg'">KG</button>
                <button type="button" :class="{ active: oneRmForm.units === 'lb' }" @click="oneRmForm.units = 'lb'">LBS</button>
              </div>
              <div class="form-grid two">
                <label>
                  <span>{{ t('repsCompleted') }}</span>
                  <input v-model.number="oneRmForm.reps" type="number" min="1" max="30" />
                  <em>{{ t('repsUnit') }}</em>
                </label>
                <label>
                  <span>{{ t('liftedWeight') }}</span>
                  <input v-model.number="oneRmForm.weight" type="number" min="1" />
                  <em>{{ oneRmForm.units.toUpperCase() }}</em>
                </label>
              </div>
            </div>
            <div class="result-card">
              <h3>{{ t('estimatedOneRm') }}</h3>
              <strong>{{ oneRmResult }}</strong>
              <span>{{ oneRmForm.units.toUpperCase() }}</span>
            </div>
          </div>
          <div class="percentage-grid">
            <div v-for="item in oneRmPercentages" :key="item.percent">
              <strong>{{ item.percent }}%</strong>
              <span>{{ item.weight }} {{ oneRmForm.units.toUpperCase() }}</span>
            </div>
          </div>
        </section>
      </section>
    </main>

    <transition name="toast">
      <div v-if="toastMessage" class="toast">{{ toastMessage }}</div>
    </transition>
  </div>
</template>

<script>
import axios from 'axios'
import { BodyChart, MUSCLE_GROUPS, ViewSide } from 'body-muscles'
import flagChina from './assets/flags/china.svg'
import flagKorea from './assets/flags/south-korea.svg'
import flagUnitedStates from './assets/flags/united-states.svg'

const API_BASE = 'http://127.0.0.1:8000'

const TOOL_META = [
  { id: 'calories' },
  { id: 'macros' },
  { id: 'one-rm' },
]

const MACRO_PLANS = [
  { id: 'balanced', carbs: 40, protein: 30, fat: 30 },
  { id: 'low-fat', carbs: 50, protein: 35, fat: 15 },
  { id: 'low-carb', carbs: 25, protein: 40, fat: 35 },
  { id: 'high-protein', carbs: 35, protein: 40, fat: 25 },
]

const PLAN_GOALS = [
  { id: 'beginner' },
  { id: 'hypertrophy' },
  { id: 'fatloss' },
  { id: 'strength' },
]

const PLAN_FREQUENCIES = [
  { value: 3 },
  { value: 4 },
  { value: 5 },
]

const WRONG_REASON_OPTIONS = [
  { id: 'form' },
  { id: 'muscle' },
  { id: 'joint' },
  { id: 'weight' },
  { id: 'path' },
  { id: 'breathing' },
]

const SELF_CHECK_QUESTIONS = [
  { id: 'form', reason: 'form' },
  { id: 'muscle', reason: 'muscle' },
  { id: 'joint', reason: 'joint' },
  { id: 'weight', reason: 'weight' },
  { id: 'path', reason: 'path' },
  { id: 'breathing', reason: 'breathing' },
]

const SELF_CHECK_NOTE_PREFIXES = [
  '训练后自检：',
  'Post-training self-check:',
  '훈련 후 자가 점검:',
]

const MASTERY_STATUS_OPTIONS = [
  { id: 'unfixed' },
  { id: 'practicing' },
  { id: 'mastered' },
]

const PLAN_SPLITS = {
  beginner: {
    3: [
      { groups: ['chest', 'lats', 'thighs-front', 'abs'] },
      { groups: ['glutes', 'thighs-back', 'front-delts', 'biceps'] },
      { groups: ['chest', 'lats', 'triceps', 'calves-front'] },
    ],
    4: [
      { groups: ['chest', 'lats', 'front-delts', 'biceps'] },
      { groups: ['thighs-front', 'glutes', 'thighs-back', 'calves-front'] },
      { groups: ['chest', 'front-delts', 'triceps', 'abs'] },
      { groups: ['lats', 'rear-delts', 'biceps', 'erectors'] },
    ],
    5: [
      { groups: ['chest', 'lats', 'abs'] },
      { groups: ['thighs-front', 'glutes', 'calves-front'] },
      { groups: ['front-delts', 'side-delts', 'biceps', 'triceps'] },
      { groups: ['chest', 'lats', 'thighs-front', 'abs'] },
      { groups: ['glutes', 'rear-delts', 'erectors', 'calves-back'] },
    ],
  },
  hypertrophy: {
    3: [
      { groups: ['chest', 'front-delts', 'side-delts', 'triceps'] },
      { groups: ['lats', 'rear-delts', 'traps', 'biceps'] },
      { groups: ['thighs-front', 'thighs-back', 'glutes', 'abs'] },
    ],
    4: [
      { groups: ['chest', 'triceps', 'front-delts'] },
      { groups: ['lats', 'biceps', 'rear-delts'] },
      { groups: ['thighs-front', 'thighs-back', 'glutes', 'calves-front'] },
      { groups: ['front-delts', 'side-delts', 'rear-delts', 'abs'] },
    ],
    5: [
      { groups: ['chest', 'front-delts', 'triceps'] },
      { groups: ['lats', 'rear-delts', 'biceps'] },
      { groups: ['thighs-front', 'glutes', 'thighs-back'] },
      { groups: ['front-delts', 'side-delts', 'biceps', 'triceps'] },
      { groups: ['abs', 'calves-front', 'traps', 'erectors'] },
    ],
  },
  fatloss: {
    3: [
      { groups: ['chest', 'lats', 'thighs-front', 'abs'] },
      { groups: ['glutes', 'thighs-front', 'thighs-back', 'calves-front'] },
      { groups: ['chest', 'lats', 'front-delts', 'triceps', 'biceps'] },
    ],
    4: [
      { groups: ['chest', 'lats', 'thighs-front', 'abs'] },
      { groups: ['glutes', 'thighs-front', 'thighs-back', 'calves-front'] },
      { groups: ['front-delts', 'side-delts', 'lats', 'triceps', 'biceps'] },
      { groups: ['abs', 'erectors', 'calves-back', 'traps'] },
    ],
    5: [
      { groups: ['chest', 'lats', 'thighs-front'] },
      { groups: ['abs', 'calves-front', 'glutes'] },
      { groups: ['front-delts', 'lats', 'thighs-back'] },
      { groups: ['glutes', 'thighs-front', 'calves-back'] },
      { groups: ['chest', 'biceps', 'triceps', 'side-delts'] },
    ],
  },
  strength: {
    3: [
      { groups: ['chest', 'lats', 'front-delts', 'triceps'] },
      { groups: ['thighs-front', 'glutes', 'thighs-back', 'erectors'] },
      { groups: ['chest', 'lats', 'thighs-front', 'abs'] },
    ],
    4: [
      { groups: ['chest', 'front-delts', 'triceps'] },
      { groups: ['thighs-front', 'glutes', 'calves-front'] },
      { groups: ['lats', 'traps', 'rear-delts', 'biceps'] },
      { groups: ['thighs-back', 'glutes', 'erectors', 'abs'] },
    ],
    5: [
      { groups: ['chest', 'front-delts', 'triceps'] },
      { groups: ['thighs-front', 'glutes', 'calves-front'] },
      { groups: ['thighs-back', 'glutes', 'erectors'] },
      { groups: ['lats', 'traps', 'biceps', 'rear-delts'] },
      { groups: ['abs', 'side-delts', 'triceps', 'calves-back'] },
    ],
  },
}

function loadStoredPlanCompletion() {
  try {
    return JSON.parse(localStorage.getItem('gym-wiki-plan-completion') || '{}')
  } catch (error) {
    return {}
  }
}

const SEARCH_SYNONYMS_OLD = String.raw`
  {
    aliases: ['鑳?, '鑳搁儴', '鑳歌倢', '鍗ф帹', '淇崸鎾?, '澶硅兏', '椋為笩'],
    keywords: ['chest', 'pectorals', 'bench press', 'push up', 'push-up', 'fly', 'flies', 'dip'],
  },
  {
    aliases: ['鑳?, '鑳岄儴', '鑳岄様鑲?, '寮曚綋鍚戜笂', '涓嬫媺', '鍒掕埞'],
    keywords: ['back', 'lats', 'lat', 'pull up', 'pull-up', 'pulldown', 'row', 'middle back'],
  },
  {
    aliases: ['鏂滄柟鑲?, '涓婅儗', '鑰歌偐'],
    keywords: ['traps', 'trapezius', 'shrug'],
  },
  {
    aliases: ['绔栬剨鑲?, '涓嬭儗', '鑵拌儗', '纭媺'],
    keywords: ['erector', 'lower back', 'deadlift', 'back extension'],
  },
  {
    aliases: ['鑲?, '鑲╅儴', '涓夎鑲?, '鎺ㄤ妇'],
    keywords: ['shoulder', 'delts', 'deltoids', 'press', 'overhead press'],
  },
  {
    aliases: ['鑲╁墠鏉?, '鍓嶆潫', '鍓嶈偐'],
    keywords: ['front delts', 'front deltoid', 'anterior deltoid', 'shoulder press', 'front raise'],
  },
  {
    aliases: ['鑲╀腑鏉?, '涓潫', '渚ц偐'],
    keywords: ['side delts', 'lateral deltoid', 'lateral raise', 'side raise'],
  },
  {
    aliases: ['鑲╁悗鏉?, '鍚庢潫', '鍚庤偐'],
    keywords: ['rear delts', 'posterior deltoid', 'reverse fly', 'face pull'],
  },
  {
    aliases: ['浜屽ご', '鑲变簩澶磋倢', '鎵嬭噦鍓嶄晶', '寮妇'],
    keywords: ['biceps', 'curl'],
  },
  {
    aliases: ['涓夊ご', '鑲变笁澶磋倢', '鎵嬭噦鍚庝晶', '鑷傚眻浼?],
    keywords: ['triceps', 'pushdown', 'extension', 'dip', 'skullcrusher'],
  },
  {
    aliases: ['灏忚噦', '鍓嶈噦', '鎻″姏', '鑵?],
    keywords: ['forearms', 'forearm', 'wrist', 'grip'],
  },
  {
    aliases: ['鑵?, '鑵归儴', '鑵硅倢', '鏍稿績', '鍗疯吂', '涓捐吙', '骞虫澘鏀拺'],
    keywords: ['abs', 'abdominals', 'core', 'crunch', 'leg raise', 'knee raise', 'plank', 'sit-up'],
  },
  {
    aliases: ['鑵?, '鑵块儴'],
    keywords: ['thighs', 'quadriceps', 'quads', 'hamstrings', 'glutes', 'calves', 'squat', 'lunge', 'leg press'],
  },
  {
    aliases: ['澶ц吙', '鑲″洓澶磋倢', '娣辫共', '绠韫?, '鑵夸妇'],
    keywords: ['thighs', 'quadriceps', 'quads', 'hamstrings', 'squat', 'lunge', 'leg press'],
  },
  {
    aliases: ['鑷€', '鑷€閮?, '鑷€澶ц倢', '鑷€妗?],
    keywords: ['glutes', 'gluteus', 'hip thrust', 'bridge', 'squat', 'lunge'],
  },
  {
    aliases: ['澶ц吙鍚庝晶', '鑵樼怀鑲?, '鑵垮集涓?],
    keywords: ['hamstrings', 'leg curl', 'romanian deadlift'],
  },
  {
    aliases: ['灏忚吙', '鎻愯傅'],
    keywords: ['calves', 'calf', 'calf raise'],
  },
  {
    aliases: ['鏉犻搩'],
    keywords: ['barbell'],
  },
  {
    aliases: ['鍝戦搩'],
    keywords: ['dumbbell'],
  },
  {
    aliases: ['缁崇储', '榫欓棬鏋?],
    keywords: ['cable'],
  },
  {
    aliases: ['鍣ㄦ', '鍥哄畾鍣ㄦ'],
    keywords: ['machine'],
  },
  {
    aliases: ['寰掓墜', '鑷噸'],
    keywords: ['bodyweight', 'push up', 'pull up'],
  },
]`

const SEARCH_SYNONYMS = [
  {
    aliases: ['胸', '胸部', '胸肌', '卧推', '俯卧撑', '夹胸', '飞鸟', '가슴'],
    keywords: ['chest', 'pectorals', 'bench press', 'push up', 'push-up', 'fly', 'flies'],
  },
  {
    aliases: ['背', '背部', '背阔肌', '引体向上', '下拉', '划船', '등', '광배근'],
    keywords: ['back', 'lats', 'lat', 'pull up', 'pull-up', 'pulldown', 'row', 'middle back'],
  },
  {
    aliases: ['斜方肌', '上背', '耸肩', '승모근'],
    keywords: ['traps', 'trapezius', 'shrug'],
  },
  {
    aliases: ['竖脊肌', '下背', '腰背', '척추기립근'],
    keywords: ['erector', 'lower back', 'back extension', 'good morning'],
  },
  {
    aliases: ['肩', '肩部', '三角肌', '어깨'],
    keywords: ['shoulder', 'shoulders', 'delts', 'deltoids', 'overhead press'],
  },
  {
    aliases: ['肩前束', '前束', '前肩', '전면 삼각근'],
    keywords: ['front delts', 'front deltoid', 'anterior deltoid', 'shoulder press', 'front raise'],
  },
  {
    aliases: ['肩中束', '中束', '侧肩', '측면 삼각근'],
    keywords: ['side delts', 'lateral deltoid', 'lateral raise', 'side raise'],
  },
  {
    aliases: ['肩后束', '后束', '后肩', '후면 삼각근'],
    keywords: ['rear delts', 'posterior deltoid', 'reverse fly', 'face pull'],
  },
  {
    aliases: ['二头', '肱二头肌', '弯举', '이두근'],
    keywords: ['biceps', 'curl'],
  },
  {
    aliases: ['三头', '肱三头肌', '臂屈伸', '삼두근'],
    keywords: ['triceps', 'pushdown', 'extension', 'skullcrusher'],
  },
  {
    aliases: ['小臂', '前臂', '握力', '手腕', '전완근'],
    keywords: ['forearms', 'forearm', 'wrist', 'grip'],
  },
  {
    aliases: ['腹', '腹部', '腹肌', '核心', '卷腹', '举腿', '平板支撑', '복근'],
    keywords: ['abs', 'abdominals', 'core', 'crunch', 'leg raise', 'knee raise', 'plank', 'sit-up'],
  },
  {
    aliases: ['腿', '腿部', '하체'],
    keywords: ['legs'],
  },
  {
    aliases: ['大腿', '股四头肌', '深蹲', '箭步蹲', '腿举', '허벅지'],
    keywords: ['thighs', 'quadriceps', 'quads', 'hamstrings', 'squat', 'lunge', 'leg press'],
  },
  {
    aliases: ['臀', '臀部', '臀大肌', '臀桥', '엉덩이'],
    keywords: ['glutes', 'gluteus', 'hip thrust', 'bridge'],
  },
  {
    aliases: ['小腿', '提踵', '종아리'],
    keywords: ['calves', 'calf', 'calf raise'],
  },
  {
    aliases: ['杠铃'],
    keywords: ['barbell'],
  },
  {
    aliases: ['哑铃'],
    keywords: ['dumbbell'],
  },
  {
    aliases: ['绳索', '龙门架'],
    keywords: ['cable'],
  },
  {
    aliases: ['器械', '固定器械'],
    keywords: ['machine'],
  },
  {
    aliases: ['徒手', '自重'],
    keywords: ['bodyweight'],
  },
]

const ESCAPE_REGEXP = /[.*+?^${}()|[\]\\]/g

const escapeRegExp = (value) => String(value).replace(ESCAPE_REGEXP, '\\$&')

const applyLanguageReplacements = (value, replacements) => {
  let result = String(value || '')
  replacements
    .slice()
    .sort((a, b) => b[0].length - a[0].length)
    .forEach(([source, target]) => {
      result = result.replace(new RegExp(escapeRegExp(source), 'gi'), target)
    })
  return result
}

const EXERCISE_NAME_TRANSLATIONS = {
  zh: {
    '90/90 hamstring': '90/90 腘绳肌拉伸',
    adductor: '内收肌拉伸',
    'adductor/groin': '内收肌/腹股沟拉伸',
    'alternate hammer curl': '交替锤式弯举',
    'alternate incline dumbbell curl': '交替上斜哑铃弯举',
    'alternating cable shoulder press': '交替绳索肩推',
    'alternating deltoid raise': '交替三角肌平举',
    'ankle circles': '踝关节绕环',
    'arm circles': '手臂绕环',
    'band assisted pull-up': '弹力带辅助引体向上',
    'band good morning': '弹力带早安式',
    'band good morning (pull through)': '弹力带早安式后拉',
    'band pull apart': '弹力带拉开',
    'barbell bench press': '杠铃卧推',
    'barbell bench press - medium grip': '中握距杠铃卧推',
    'barbell curl': '杠铃弯举',
    'barbell glute bridge': '杠铃臀桥',
    'barbell guillotine bench press': '杠铃颈前卧推',
    'barbell hip thrust': '杠铃臀推',
    'barbell incline bench press - medium grip': '中握距上斜杠铃卧推',
    'pull ups': '引体向上',
    'dumbbell seated overhead press': '坐姿哑铃肩上推举',
    'barbell squat': '杠铃深蹲',
    'bench press - with bands': '弹力带卧推',
    'decline barbell bench press': '下斜杠铃卧推',
    'decline dumbbell bench press': '下斜哑铃卧推',
    'dumbbell bench press': '哑铃卧推',
    'dumbbell bench press with neutral grip': '中立握哑铃卧推',
    'hanging knee raises': '悬垂举膝',
    'flat bench cable flyes': '平板绳索飞鸟',
    'hammer grip incline db bench press': '锤式握法上斜哑铃卧推',
    'incline dumbbell bench with palms facing in': '掌心相对上斜哑铃卧推',
    'machine bench press': '器械卧推',
    'one arm dumbbell bench press': '单臂哑铃卧推',
    'one-arm flat bench dumbbell flye': '单臂平板哑铃飞鸟',
    'smith machine bench press': '史密斯机卧推',
    'smith machine incline bench press': '史密斯机上斜卧推',
    'wide-grip barbell bench press': '宽握杠铃卧推',
    'wide-grip decline barbell bench press': '宽握下斜杠铃卧推',
    'barbell rear delt row': '杠铃后束划船',
    'bent over dumbbell rear delt raise with head on bench': '头靠凳俯身哑铃后束平举',
    'cable rear delt fly': '绳索后束飞鸟',
    'cable rope rear-delt rows': '绳索后束划船',
    'dumbbell one-arm upright row': '单臂哑铃直立划船',
    'dumbbell raise': '哑铃侧平举',
    'face pull': '绳索面拉',
    'lying rear delt raise': '俯卧后束平举',
    'reverse flyes': '反向飞鸟',
    'reverse flyes with external rotation': '外旋反向飞鸟',
    'reverse machine flyes': '反向器械飞鸟',
    'seated bent-over rear delt raise': '坐姿俯身后束平举',
    'shoulder circles': '肩部绕环',
    'shoulder raise': '肩部上提',
    'single dumbbell raise': '单哑铃前平举',
    'sled reverse flye': '雪橇反向飞鸟',
    'smith machine one-arm upright row': '史密斯单臂直立划船',
    'standing low-pulley deltoid raise': '站姿低位绳索三角肌平举',
    'upright barbell row': '杠铃直立划船',
  },
  ko: {
    '90/90 hamstring': '90/90 햄스트링 스트레칭',
    adductor: '내전근 스트레칭',
    'adductor/groin': '내전근/서혜부 스트레칭',
    'alternate hammer curl': '얼터네이트 해머 컬',
    'alternate incline dumbbell curl': '얼터네이트 인클라인 덤벨 컬',
    'alternating cable shoulder press': '교대 케이블 숄더 프레스',
    'alternating deltoid raise': '교대 삼각근 레이즈',
    'ankle circles': '발목 돌리기',
    'arm circles': '암 서클',
    'band assisted pull-up': '밴드 보조 풀업',
    'band good morning': '밴드 굿모닝',
    'band good morning (pull through)': '밴드 굿모닝 풀스루',
    'band pull apart': '밴드 풀 어파트',
    'barbell bench press': '바벨 벤치 프레스',
    'barbell bench press - medium grip': '미디엄 그립 바벨 벤치 프레스',
    'barbell curl': '바벨 컬',
    'barbell glute bridge': '바벨 글루트 브리지',
    'barbell guillotine bench press': '바벨 길로틴 벤치 프레스',
    'barbell hip thrust': '바벨 힙 쓰러스트',
    'barbell incline bench press - medium grip': '미디엄 그립 인클라인 바벨 벤치 프레스',
    'pull ups': '풀업',
    'dumbbell seated overhead press': '앉아서 덤벨 오버헤드 프레스',
    'barbell squat': '바벨 스쿼트',
    'bench press - with bands': '밴드 벤치 프레스',
    'decline barbell bench press': '디클라인 바벨 벤치 프레스',
    'decline dumbbell bench press': '디클라인 덤벨 벤치 프레스',
    'dumbbell bench press': '덤벨 벤치 프레스',
    'dumbbell bench press with neutral grip': '뉴트럴 그립 덤벨 벤치 프레스',
    'hanging knee raises': '행잉 니 레이즈',
    'flat bench cable flyes': '플랫 벤치 케이블 플라이',
    'hammer grip incline db bench press': '해머 그립 인클라인 덤벨 벤치 프레스',
    'incline dumbbell bench with palms facing in': '뉴트럴 그립 인클라인 덤벨 벤치 프레스',
    'machine bench press': '머신 벤치 프레스',
    'one arm dumbbell bench press': '원암 덤벨 벤치 프레스',
    'one-arm flat bench dumbbell flye': '원암 플랫 벤치 덤벨 플라이',
    'smith machine bench press': '스미스 머신 벤치 프레스',
    'smith machine incline bench press': '스미스 머신 인클라인 벤치 프레스',
    'wide-grip barbell bench press': '와이드 그립 바벨 벤치 프레스',
    'wide-grip decline barbell bench press': '와이드 그립 디클라인 바벨 벤치 프레스',
    'barbell rear delt row': '바벨 리어 델트 로우',
    'bent over dumbbell rear delt raise with head on bench': '벤치 지지 벤트오버 덤벨 리어 델트 레이즈',
    'cable rear delt fly': '케이블 리어 델트 플라이',
    'cable rope rear-delt rows': '케이블 로프 리어 델트 로우',
    'dumbbell one-arm upright row': '원암 덤벨 업라이트 로우',
    'dumbbell raise': '덤벨 레이즈',
    'face pull': '페이스 풀',
    'lying rear delt raise': '라잉 리어 델트 레이즈',
    'reverse flyes': '리버스 플라이',
    'reverse flyes with external rotation': '외회전 리버스 플라이',
    'reverse machine flyes': '리버스 머신 플라이',
    'seated bent-over rear delt raise': '시티드 벤트오버 리어 델트 레이즈',
    'shoulder circles': '숄더 서클',
    'shoulder raise': '숄더 레이즈',
    'single dumbbell raise': '싱글 덤벨 레이즈',
    'sled reverse flye': '슬레드 리버스 플라이',
    'smith machine one-arm upright row': '스미스 머신 원암 업라이트 로우',
    'standing low-pulley deltoid raise': '스탠딩 로우 풀리 델토이드 레이즈',
    'upright barbell row': '바벨 업라이트 로우',
  },
}

const EXERCISE_NAME_REPLACEMENTS = {
  zh: [
    ['hammer grip', '锤式握法'],
    ['palms facing in', '掌心相对'],
    ['neutral grip', '中立握'],
    ['guillotine', '颈前'],
    ['db', '哑铃'],
    ['smith machine', '史密斯机'],
    ['exercise ball', '健身球'],
    ['bosu ball', 'Bosu 球'],
    ['bodyweight', '徒手'],
    ['body only', '徒手'],
    ['barbell', '杠铃'],
    ['dumbbell', '哑铃'],
    ['kettlebell', '壶铃'],
    ['cable', '绳索'],
    ['machine', '器械'],
    ['band assisted', '弹力带辅助'],
    ['with bands', '弹力带'],
    ['bands', '弹力带'],
    ['weighted', '负重'],
    ['decline', '下斜'],
    ['incline', '上斜'],
    ['flat bench', '平板凳'],
    ['close-grip', '窄握'],
    ['wide-grip', '宽握'],
    ['medium grip', '中握距'],
    ['one arm', '单臂'],
    ['one-arm', '单臂'],
    ['single-arm', '单臂'],
    ['single leg', '单腿'],
    ['single-leg', '单腿'],
    ['one leg', '单腿'],
    ['one-leg', '单腿'],
    ['alternating', '交替'],
    ['alternate', '交替'],
    ['seated', '坐姿'],
    ['standing', '站姿'],
    ['lying', '仰卧'],
    ['kneeling', '跪姿'],
    ['bent-over', '俯身'],
    ['bent over', '俯身'],
    ['overhead', '肩上'],
    ['military', '军式'],
    ['front', '前平'],
    ['side', '侧向'],
    ['lateral', '侧平'],
    ['rear', '后束'],
    ['reverse', '反向'],
    ['bench press', '卧推'],
    ['shoulder press', '肩推'],
    ['lat pulldown', '高位下拉'],
    ['pulldown', '下拉'],
    ['pull-up', '引体向上'],
    ['pull up', '引体向上'],
    ['pull ups', '引体向上'],
    ['chin-up', '反握引体'],
    ['row', '划船'],
    ['crunches', '卷腹'],
    ['crunch', '卷腹'],
    ['knee raise', '举膝'],
    ['hip raise', '抬髋'],
    ['leg raise', '举腿'],
    ['raise', '抬举'],
    ['curl', '弯举'],
    ['extension', '伸展'],
    ['press', '推举'],
    ['squat', '深蹲'],
    ['deadlift', '硬拉'],
    ['lunge', '箭步蹲'],
    ['shrug', '耸肩'],
    ['flyes', '飞鸟'],
    ['flies', '飞鸟'],
    ['fly', '飞鸟'],
    ['dip', '臂屈伸'],
    ['push up', '俯卧撑'],
    ['push-up', '俯卧撑'],
    ['triceps', '肱三头肌'],
    ['biceps', '肱二头肌'],
    ['forearm', '前臂'],
    ['wrist', '手腕'],
    ['calf', '小腿'],
    ['calves', '小腿'],
    ['glute', '臀部'],
    ['hamstring', '腘绳肌'],
    ['bridge', '臀桥'],
    ['plank', '平板支撑'],
    ['stretch', '拉伸'],
    ['walk', '行走'],
    ['carry', '搬运'],
    ['circles', '绕环'],
    ['rotations', '旋转'],
    ['rotation', '旋转'],
  ],
  ko: [
    ['hammer grip', '해머 그립'],
    ['palms facing in', '뉴트럴 그립'],
    ['neutral grip', '뉴트럴 그립'],
    ['guillotine', '길로틴'],
    ['db', '덤벨'],
    ['smith machine', '스미스 머신'],
    ['exercise ball', '짐볼'],
    ['bosu ball', 'Bosu 볼'],
    ['bodyweight', '맨몸'],
    ['body only', '맨몸'],
    ['barbell', '바벨'],
    ['dumbbell', '덤벨'],
    ['kettlebell', '케틀벨'],
    ['cable', '케이블'],
    ['machine', '머신'],
    ['band assisted', '밴드 보조'],
    ['with bands', '밴드'],
    ['bands', '밴드'],
    ['weighted', '중량'],
    ['decline', '디클라인'],
    ['incline', '인클라인'],
    ['flat bench', '플랫 벤치'],
    ['close-grip', '클로즈 그립'],
    ['wide-grip', '와이드 그립'],
    ['medium grip', '미디엄 그립'],
    ['one arm', '원암'],
    ['one-arm', '원암'],
    ['single-arm', '원암'],
    ['single leg', '싱글 레그'],
    ['single-leg', '싱글 레그'],
    ['one leg', '싱글 레그'],
    ['one-leg', '싱글 레그'],
    ['alternating', '교대'],
    ['alternate', '교대'],
    ['seated', '시티드'],
    ['standing', '스탠딩'],
    ['lying', '라잉'],
    ['kneeling', '닐링'],
    ['bent-over', '벤트오버'],
    ['bent over', '벤트오버'],
    ['overhead', '오버헤드'],
    ['military', '밀리터리'],
    ['front', '프론트'],
    ['side', '사이드'],
    ['lateral', '레터럴'],
    ['rear', '리어'],
    ['reverse', '리버스'],
    ['bench press', '벤치 프레스'],
    ['shoulder press', '숄더 프레스'],
    ['lat pulldown', '랫 풀다운'],
    ['pulldown', '풀다운'],
    ['pull-up', '풀업'],
    ['pull up', '풀업'],
    ['pull ups', '풀업'],
    ['chin-up', '친업'],
    ['row', '로우'],
    ['crunches', '크런치'],
    ['crunch', '크런치'],
    ['knee raise', '니 레이즈'],
    ['hip raise', '힙 레이즈'],
    ['leg raise', '레그 레이즈'],
    ['raise', '레이즈'],
    ['curl', '컬'],
    ['extension', '익스텐션'],
    ['press', '프레스'],
    ['squat', '스쿼트'],
    ['deadlift', '데드리프트'],
    ['lunge', '런지'],
    ['shrug', '슈러그'],
    ['flyes', '플라이'],
    ['flies', '플라이'],
    ['fly', '플라이'],
    ['dip', '딥'],
    ['push up', '푸시업'],
    ['push-up', '푸시업'],
    ['triceps', '삼두근'],
    ['biceps', '이두근'],
    ['forearm', '전완'],
    ['wrist', '손목'],
    ['calf', '종아리'],
    ['calves', '종아리'],
    ['glute', '둔근'],
    ['hamstring', '햄스트링'],
    ['bridge', '브리지'],
    ['plank', '플랭크'],
    ['stretch', '스트레칭'],
    ['walk', '워크'],
    ['carry', '캐리'],
    ['circles', '서클'],
    ['rotations', '회전'],
    ['rotation', '회전'],
  ],
}

const EXERCISE_TEXT_REPLACEMENTS = {
  zh: [
    ['Repeat for the recommended amount of repetitions.', '按建议次数重复。'],
    ['Repeat for the recommended number of repetitions.', '按建议次数重复。'],
    ['Slowly come back to the starting position.', '缓慢回到起始位置。'],
    ['Slowly return to the starting position.', '缓慢回到起始位置。'],
    ['Return to the starting position.', '回到起始位置。'],
    ['Pause briefly', '短暂停顿'],
    ['Hold the contraction', '保持收缩'],
    ['Select the appropriate weight', '选择合适重量'],
    ['Select an appropriate weight', '选择合适重量'],
    ['Attach', '连接'],
    ['Adjust', '调整'],
    ['Sit down', '坐下'],
    ['Sit on', '坐在'],
    ['Lie down', '躺下'],
    ['Lay down', '躺下'],
    ['Stand up', '站起'],
    ['Stand with your feet shoulder-width apart', '双脚与肩同宽站立'],
    ['Stand with your feet', '双脚站立'],
    ['Keep your back straight', '保持背部挺直'],
    ['Keep your chest up', '保持挺胸'],
    ['Keep your elbows close to your body', '肘部靠近身体两侧'],
    ['Keep your upper arms stationary', '保持上臂固定'],
    ['Keep your torso stationary', '保持躯干稳定'],
    ['Keep your arms straight', '保持手臂伸直'],
    ['Keep the movement controlled', '保持动作受控'],
    ['without swinging', '不要借助摆动'],
    ['with control', '有控制地'],
    ['under control', '保持控制'],
    ['breathe out', '呼气'],
    ['exhale', '呼气'],
    ['inhale', '吸气'],
    ['slowly', '缓慢'],
    ['contract your', '收缩'],
    ['squeeze your', '收紧'],
    ['lower the weight', '下放重量'],
    ['lower the bar', '下放杠铃'],
    ['lower the dumbbells', '下放哑铃'],
    ['raise the weight', '抬起重量'],
    ['raise the dumbbells', '抬起哑铃'],
    ['press the bar', '推起杠铃'],
    ['press the dumbbells', '推起哑铃'],
    ['pull the bar', '拉动横杆'],
    ['pull the handle', '拉动把手'],
    ['pull the handles', '拉动把手'],
    ['bend your elbows', '弯曲肘部'],
    ['extend your elbows', '伸展肘部'],
    ['bend your knees', '弯曲膝盖'],
    ['extend your knees', '伸展膝盖'],
    ['starting position', '起始位置'],
    ['the start position', '起始位置'],
    ['at the top', '在顶部'],
    ['at the bottom', '在底部'],
    ['your chest', '胸部'],
    ['your shoulders', '肩部'],
    ['your back', '背部'],
    ['your hips', '髋部'],
    ['your knees', '膝盖'],
    ['your elbows', '肘部'],
    ['your arms', '手臂'],
    ['your feet', '双脚'],
    ['your hands', '双手'],
    ['barbell', '杠铃'],
    ['dumbbells', '哑铃'],
    ['dumbbell', '哑铃'],
    ['cable', '绳索'],
    ['bench', '卧推凳'],
    ['pulley', '滑轮'],
    ['handle', '把手'],
    ['rope', '绳索'],
    ['mat', '垫子'],
    ['floor', '地面'],
    ['weight', '重量'],
    ['repetitions', '次数'],
    ['reps', '次数'],
  ],
  ko: [
    ['Repeat for the recommended amount of repetitions.', '권장 반복 횟수만큼 반복합니다.'],
    ['Repeat for the recommended number of repetitions.', '권장 반복 횟수만큼 반복합니다.'],
    ['Slowly come back to the starting position.', '천천히 시작 자세로 돌아옵니다.'],
    ['Slowly return to the starting position.', '천천히 시작 자세로 돌아옵니다.'],
    ['Return to the starting position.', '시작 자세로 돌아옵니다.'],
    ['Pause briefly', '잠시 멈춥니다'],
    ['Hold the contraction', '수축을 유지합니다'],
    ['Select the appropriate weight', '적절한 중량을 선택합니다'],
    ['Select an appropriate weight', '적절한 중량을 선택합니다'],
    ['Attach', '연결합니다'],
    ['Adjust', '조절합니다'],
    ['Sit down', '앉습니다'],
    ['Sit on', '앉습니다'],
    ['Lie down', '눕습니다'],
    ['Lay down', '눕습니다'],
    ['Stand up', '일어섭니다'],
    ['Stand with your feet shoulder-width apart', '발을 어깨너비로 벌리고 섭니다'],
    ['Stand with your feet', '발을 두고 섭니다'],
    ['Keep your back straight', '등을 곧게 유지합니다'],
    ['Keep your chest up', '가슴을 세웁니다'],
    ['Keep your elbows close to your body', '팔꿈치를 몸 옆에 가깝게 유지합니다'],
    ['Keep your upper arms stationary', '상완을 고정합니다'],
    ['Keep your torso stationary', '몸통을 안정적으로 유지합니다'],
    ['Keep your arms straight', '팔을 곧게 유지합니다'],
    ['Keep the movement controlled', '동작을 통제하며 수행합니다'],
    ['without swinging', '반동을 사용하지 않습니다'],
    ['with control', '통제하며'],
    ['under control', '통제하며'],
    ['breathe out', '숨을 내쉽니다'],
    ['exhale', '숨을 내쉽니다'],
    ['inhale', '숨을 들이마십니다'],
    ['slowly', '천천히'],
    ['contract your', '수축합니다'],
    ['squeeze your', '조입니다'],
    ['lower the weight', '중량을 내립니다'],
    ['lower the bar', '바벨을 내립니다'],
    ['lower the dumbbells', '덤벨을 내립니다'],
    ['raise the weight', '중량을 들어 올립니다'],
    ['raise the dumbbells', '덤벨을 들어 올립니다'],
    ['press the bar', '바벨을 밀어 올립니다'],
    ['press the dumbbells', '덤벨을 밀어 올립니다'],
    ['pull the bar', '바를 당깁니다'],
    ['pull the handle', '손잡이를 당깁니다'],
    ['pull the handles', '손잡이를 당깁니다'],
    ['bend your elbows', '팔꿈치를 굽힙니다'],
    ['extend your elbows', '팔꿈치를 폅니다'],
    ['bend your knees', '무릎을 굽힙니다'],
    ['extend your knees', '무릎을 폅니다'],
    ['starting position', '시작 자세'],
    ['the start position', '시작 자세'],
    ['at the top', '상단에서'],
    ['at the bottom', '하단에서'],
    ['your chest', '가슴'],
    ['your shoulders', '어깨'],
    ['your back', '등'],
    ['your hips', '엉덩이'],
    ['your knees', '무릎'],
    ['your elbows', '팔꿈치'],
    ['your arms', '팔'],
    ['your feet', '발'],
    ['your hands', '손'],
    ['barbell', '바벨'],
    ['dumbbells', '덤벨'],
    ['dumbbell', '덤벨'],
    ['cable', '케이블'],
    ['bench', '벤치'],
    ['pulley', '풀리'],
    ['handle', '손잡이'],
    ['rope', '로프'],
    ['mat', '매트'],
    ['floor', '바닥'],
    ['weight', '중량'],
    ['repetitions', '반복'],
    ['reps', '반복'],
  ],
}

const SEARCH_ACTION_SYNONYMS = [
  {
    aliases: ['卧推', '推胸', '벤치프레스', '벤치 프레스'],
    keywords: ['bench press', 'benchpress', 'press'],
  },
  {
    aliases: ['深蹲', '스쿼트'],
    keywords: ['squat'],
  },
  {
    aliases: ['硬拉', '데드리프트'],
    keywords: ['deadlift'],
  },
  {
    aliases: ['弯举', '컬'],
    keywords: ['curl'],
  },
  {
    aliases: ['臂屈伸', '下压', '伸展', '익스텐션', '푸시다운'],
    keywords: ['extension', 'pushdown', 'dip'],
  },
  {
    aliases: ['飞鸟', '夹胸', '플라이'],
    keywords: ['fly', 'flies', 'flyes'],
  },
  {
    aliases: ['划船', '로우'],
    keywords: ['row'],
  },
  {
    aliases: ['下拉', '풀다운'],
    keywords: ['pulldown', 'lat pulldown'],
  },
  {
    aliases: ['卷腹', '크런치'],
    keywords: ['crunch'],
  },
  {
    aliases: ['举腿', '举膝', '레그 레이즈', '니 레이즈'],
    keywords: ['leg raise', 'knee raise', 'raise'],
  },
  {
    aliases: ['提踵', '카프 레이즈'],
    keywords: ['calf raise', 'calf'],
  },
  {
    aliases: ['耸肩', '슈러그'],
    keywords: ['shrug'],
  },
  {
    aliases: ['肩后束划船', '后束划船', '리어 델트 로우', '후면 삼각근 로우'],
    keywords: ['rear delt row', 'rear-delt row', 'rear delt rows', 'rear-delt rows'],
  },
  {
    aliases: ['后束飞鸟', '反向飞鸟', '俯身飞鸟', '리버스 플라이', '리어 델트 플라이', '후면 삼각근 플라이'],
    keywords: ['reverse fly', 'reverse flye', 'reverse flyes', 'rear delt fly', 'rear delt raise', 'rear lateral raise'],
  },
  {
    aliases: ['面拉', '绳索面拉', '페이스 풀'],
    keywords: ['face pull'],
  },
  {
    aliases: ['直立划船', '杠铃直立划船', '哑铃直立划船', '업라이트 로우'],
    keywords: ['upright row'],
  },
  {
    aliases: ['三角肌平举', '侧平举', '低位绳索平举', '델토이드 레이즈', '레터럴 레이즈'],
    keywords: ['deltoid raise', 'lateral raise', 'side lateral'],
  },
  {
    aliases: ['肩部绕环', '肩绕环', '肩部热身', '숄더 서클', '어깨 회전'],
    keywords: ['shoulder circles', 'arm circles'],
  },
]


const MUSCLE_FILTERS = [
  {
    id: 'chest',
    side: 'front',
    label: '胸部',
    color: '#e11d48',
    muscles: MUSCLE_GROUPS.Chest,
  },
  {
    id: 'front-delts',
    side: 'front',
    label: '肩前束',
    color: '#f97316',
    muscles: ['shoulder-front-left', 'shoulder-front-right'],
  },
  {
    id: 'side-delts',
    side: 'front',
    label: '肩中束',
    color: '#f59e0b',
    muscles: ['shoulder-side-left', 'shoulder-side-right'],
  },
  {
    id: 'biceps',
    side: 'front',
    label: '肱二头肌',
    color: '#2563eb',
    muscles: ['biceps-left', 'biceps-right'],
  },
  {
    id: 'forearms-front',
    side: 'front',
    label: '小臂',
    color: '#0891b2',
    muscles: ['forearm-left', 'forearm-right'],
  },
  {
    id: 'abs',
    side: 'front',
    label: '腹肌',
    color: '#7c3aed',
    muscles: MUSCLE_GROUPS.Abdominals,
  },
  {
    id: 'thighs-front',
    side: 'front',
    label: '大腿',
    color: '#16a34a',
    muscles: [
      'quads-left',
      'quads-right',
      'adductors-left',
      'adductors-right',
      'hip-flexor-left',
      'hip-flexor-right',
    ],
  },
  {
    id: 'calves-front',
    side: 'front',
    label: '小腿',
    color: '#65a30d',
    muscles: ['tibialis-anterior-left', 'tibialis-anterior-right'],
  },
  {
    id: 'traps',
    side: 'back',
    label: '斜方肌',
    color: '#0f766e',
    muscles: [
      'traps-upper-left',
      'traps-mid-left',
      'traps-lower-left',
      'traps-upper-right',
      'traps-mid-right',
      'traps-lower-right',
    ],
  },
  {
    id: 'erectors',
    side: 'back',
    label: '竖脊肌',
    color: '#475569',
    muscles: [
      'lower-back-erectors-left',
      'lower-back-ql-left',
      'lower-back-erectors-right',
      'lower-back-ql-right',
      'spine',
    ],
  },
  {
    id: 'lats',
    side: 'back',
    label: '背阔肌',
    color: '#0284c7',
    muscles: [
      'lats-upper-left',
      'lats-mid-left',
      'lats-lower-left',
      'lats-upper-right',
      'lats-mid-right',
      'lats-lower-right',
    ],
  },
  {
    id: 'rear-delts',
    side: 'back',
    label: '肩后束',
    color: '#c026d3',
    muscles: ['deltoid-rear-left', 'deltoid-rear-right'],
  },
  {
    id: 'triceps',
    side: 'back',
    label: '肱三头肌',
    color: '#4f46e5',
    muscles: [
      'triceps-long-left',
      'triceps-lateral-left',
      'triceps-long-right',
      'triceps-lateral-right',
    ],
  },
  {
    id: 'forearms-back',
    side: 'back',
    label: '小臂',
    color: '#0e7490',
    muscles: [
      'forearm-flexors-left',
      'forearm-extensors-left',
      'forearm-flexors-right',
      'forearm-extensors-right',
    ],
  },
  {
    id: 'glutes',
    side: 'back',
    label: '臀大肌',
    color: '#db2777',
    muscles: [
      'gluteus-medius-left',
      'gluteus-maximus-left',
      'gluteus-medius-right',
      'gluteus-maximus-right',
    ],
  },
  {
    id: 'thighs-back',
    side: 'back',
    label: '大腿',
    color: '#15803d',
    muscles: [
      'hamstrings-medial-left',
      'hamstrings-lateral-left',
      'hamstrings-medial-right',
      'hamstrings-lateral-right',
    ],
  },
  {
    id: 'calves-back',
    side: 'back',
    label: '小腿',
    color: '#4d7c0f',
    muscles: [
      'calves-gastroc-medial-left',
      'calves-gastroc-lateral-left',
      'calves-soleus-left',
      'calves-gastroc-medial-right',
      'calves-gastroc-lateral-right',
      'calves-soleus-right',
    ],
  },
]

const FILTER_BY_ID = MUSCLE_FILTERS.reduce((map, filter) => {
  map[filter.id] = filter
  return map
}, {})

const MUSCLE_ID_TO_FILTER = MUSCLE_FILTERS.reduce((map, filter) => {
  filter.muscles.forEach((muscleId) => {
    map[muscleId] = filter.id
  })
  return map
}, {})

const EXERCISE_GROUP_OVERRIDES = {
  'barbell bench press': ['chest'],
  'barbell bench press - medium grip': ['chest'],
  'dumbbell seated overhead press': ['front-delts'],
  'barbell squat': ['thighs-front', 'glutes'],
  'hanging knee raises': ['abs'],
  'pull ups': ['lats'],
  'alternating deltoid raise': ['side-delts'],
  'arm circles': ['side-delts'],
  'bent over low-pulley side lateral': ['side-delts'],
  'cable seated lateral raise': ['side-delts'],
  'dumbbell one-arm upright row': ['side-delts'],
  'dumbbell raise': ['side-delts'],
  'lateral raise - with bands': ['side-delts'],
  'lying one-arm lateral raise': ['side-delts'],
  'one-arm incline lateral raise': ['side-delts'],
  'one-arm side laterals': ['side-delts'],
  'seated side lateral raise': ['side-delts'],
  'shoulder circles': ['side-delts'],
  'shoulder raise': ['side-delts'],
  'side lateral raise': ['side-delts'],
  'side laterals to front raise': ['side-delts'],
  'single dumbbell raise': ['side-delts'],
  'smith machine one-arm upright row': ['side-delts'],
  'standing low-pulley deltoid raise': ['side-delts'],
  'upright barbell row': ['side-delts'],
  'band pull apart': ['rear-delts'],
  'barbell rear delt row': ['rear-delts'],
  'bent over dumbbell rear delt raise with head on bench': ['rear-delts'],
  'cable rear delt fly': ['rear-delts'],
  'cable rope rear-delt rows': ['rear-delts'],
  'dumbbell lying one-arm rear lateral raise': ['rear-delts'],
  'dumbbell lying rear lateral raise': ['rear-delts'],
  'face pull': ['rear-delts'],
  'lying rear delt raise': ['rear-delts'],
  'reverse flyes': ['rear-delts'],
  'reverse flyes with external rotation': ['rear-delts'],
  'reverse machine flyes': ['rear-delts'],
  'seated bent-over rear delt raise': ['rear-delts'],
  'sled reverse flye': ['rear-delts'],
}

const EXERCISE_CONTENT_TRANSLATIONS = {
  'barbell bench press': {
    zh: {
      description: '1.平躺在卧推凳上，双脚踩稳地面，双臂伸直将杠铃从架上取下。\n\n2.有控制地将杠铃下放到胸部中段。\n\n3.向上推起杠铃，直到肘部接近伸直并保持稳定。',
      key_points: '1.肩胛骨向后下方收紧，并稳定贴在卧推凳上。\n\n2.双脚始终踩稳，臀部不要离开卧推凳。\n\n3.手腕保持中立，尽量让手腕位于肘部正上方。\n\n4.不要让杠铃在胸口反弹，推起和下放都要保持控制。',
    },
    en: {
      description: '1.Lay flat on the bench with your feet on the ground. With straight arms, unrack the bar.\n\n2.Lower the bar to your mid chest.\n\n3.Press the bar upward until your elbows are nearly locked out with control.',
      key_points: '1.Keep your shoulder blades pulled back and pressed into the bench.\n\n2.Keep your feet planted and hips on the bench throughout the press.\n\n3.Keep wrists stacked over elbows and lower the bar under control to mid chest.\n\n4.Do not bounce the bar off your chest; press smoothly and lock out with control.',
    },
    ko: {
      description: '1.벤치에 등을 대고 누운 뒤 발을 바닥에 단단히 고정하고, 팔을 편 상태로 바벨을 랙에서 들어냅니다.\n\n2.바벨을 가슴 중앙까지 천천히 내립니다.\n\n3.팔꿈치가 거의 펴질 때까지 바벨을 안정적으로 밀어 올립니다.',
      key_points: '1.견갑골을 뒤로 당겨 벤치에 단단히 고정하세요.\n\n2.발은 바닥에 고정하고 엉덩이가 벤치에서 뜨지 않게 유지하세요.\n\n3.손목은 중립을 유지하고 손목이 팔꿈치 위에 오도록 합니다.\n\n4.바벨을 가슴에서 튕기지 말고 내릴 때와 밀 때 모두 통제하세요.',
    },
  },
  'pull ups': {
    zh: {
      description: '1.双手正握横杆，手臂和肩部充分伸展，身体自然悬垂。\n\n2.向上拉起身体，直到下巴超过横杆。\n\n3.有控制地下放身体，回到起始位置。',
      key_points: '1.从静止悬垂开始，避免身体前后摆动。\n\n2.想象用肘部向下向后拉，优先使用背阔肌发力。\n\n3.胸部微微上提，避免耸肩到耳朵附近。\n\n4.下放时保持控制，手臂完全伸展后再开始下一次。',
    },
    en: {
      description: '1.Grasp the bar with an overhand grip, arms and shoulders fully extended.\n\n2.Pull your body up until your chin is above the bar.\n\n3.Lower your body back to the starting position.',
      key_points: '1.Start from a still dead hang and avoid swinging your body.\n\n2.Pull your elbows down and back, using your lats instead of only your arms.\n\n3.Keep your chest lifted and avoid shrugging your shoulders toward your ears.\n\n4.Lower under control until your arms are fully extended before the next rep.',
    },
    ko: {
      description: '1.오버핸드 그립으로 바를 잡고 팔과 어깨를 충분히 편 상태로 매달립니다.\n\n2.턱이 바 위로 올라갈 때까지 몸을 끌어올립니다.\n\n3.몸을 천천히 내려 시작 자세로 돌아갑니다.',
      key_points: '1.흔들림 없는 데드행에서 시작하고 몸이 앞뒤로 흔들리지 않게 하세요.\n\n2.팔만 쓰지 말고 팔꿈치를 아래와 뒤로 당긴다는 느낌으로 광배근을 사용하세요.\n\n3.가슴을 살짝 들어 올리고 어깨가 귀 쪽으로 올라가지 않게 합니다.\n\n4.팔이 완전히 펴질 때까지 천천히 내려온 뒤 다음 반복을 시작하세요.',
    },
  },
  'dumbbell seated overhead press': {
    zh: {
      description: '1.坐在带靠背的凳子上，将哑铃举到肩部高度，掌心朝前。\n\n2.向上推起哑铃，并在顶部短暂停顿。\n\n3.有控制地将哑铃下放回肩部高度。',
      key_points: '1.背部贴住靠背，肋骨不要过度外翻，核心保持收紧。\n\n2.哑铃沿肩部上方的稳定路径向上推起。\n\n3.手腕保持中立，前臂尽量接近垂直，避免手肘过度外展。\n\n4.下放时保持控制，不要让哑铃快速掉落。',
    },
    en: {
      description: '1.Sit on a bench with back support. Raise the dumbbells to shoulder height with your palms forward.\n\n2.Press the dumbbells upward and pause briefly at the top.\n\n3.Lower the weights back to shoulder height with control.',
      key_points: '1.Keep your back supported, ribs down, and core braced during the press.\n\n2.Press the dumbbells upward in a controlled path over your shoulders.\n\n3.Keep wrists neutral and forearms close to vertical; avoid excessive elbow flare.\n\n4.Lower the dumbbells to shoulder height with control instead of dropping them.',
    },
    ko: {
      description: '1.등받이가 있는 벤치에 앉아 손바닥이 앞을 향하게 하고 덤벨을 어깨 높이로 듭니다.\n\n2.덤벨을 위로 밀어 올리고 상단에서 잠시 멈춥니다.\n\n3.덤벨을 어깨 높이까지 천천히 내립니다.',
      key_points: '1.등을 등받이에 붙이고 갈비뼈가 과하게 들리지 않도록 하며 코어를 고정하세요.\n\n2.덤벨을 어깨 위 안정적인 경로로 밀어 올리세요.\n\n3.손목은 중립을 유지하고 전완은 최대한 수직에 가깝게 둡니다.\n\n4.덤벨을 떨어뜨리지 말고 어깨 높이까지 천천히 내리세요.',
    },
  },
  'barbell squat': {
    zh: {
      description: '1.双脚与肩同宽站立，保持背部自然曲线，挺胸并收紧上背。\n\n2.将杠铃放在上背部，站直后从架上取下，向后退一步。\n\n3.屈膝下蹲，在保持背部姿势的前提下让髋部下降。\n\n4.用腿部发力站回起始位置，并在顶部呼气。',
      key_points: '1.全程收紧核心，保持脊柱中立。\n\n2.膝盖方向跟脚尖一致，避免膝盖向内塌陷。\n\n3.脚跟不要离地，髋部向两脚之间下坐。\n\n4.起身时从脚掌中部发力，避免臀部先抬而胸部滞后。',
    },
    en: {
      description: '1.Stand with your feet shoulder-width apart. Maintain the natural arch in your back, squeeze your shoulder blades, and lift your chest.\n\n2.Place the bar across your upper back, unrack it by standing tall, and take a step back.\n\n3.Bend your knees and lower your hips while keeping your back position stable.\n\n4.Stand back up by driving through your legs and exhale at the top.',
      key_points: '1.Brace your core and keep a neutral spine throughout the entire movement.\n\n2.Track your knees in the same direction as your toes; avoid knee collapse inward.\n\n3.Keep your heels on the floor and sit your hips down between your feet.\n\n4.Drive up through the mid foot and avoid letting your hips rise before your chest.',
    },
    ko: {
      description: '1.발을 어깨너비로 벌리고 서서 허리의 자연스러운 곡선을 유지하며 가슴을 들어 올립니다.\n\n2.바벨을 상부 등에 올리고 일어서서 랙에서 빼낸 뒤 한 걸음 뒤로 물러납니다.\n\n3.등 자세를 유지한 채 무릎을 굽히고 엉덩이를 아래로 내립니다.\n\n4.다리로 바닥을 밀며 시작 자세로 일어서고 상단에서 숨을 내쉽니다.',
      key_points: '1.동작 전체에서 코어를 조이고 척추 중립을 유지하세요.\n\n2.무릎은 발끝과 같은 방향으로 움직이고 안쪽으로 무너지지 않게 합니다.\n\n3.뒤꿈치가 뜨지 않게 하고 엉덩이를 양발 사이로 내려앉히세요.\n\n4.발 중앙으로 밀어 올라오며 엉덩이가 가슴보다 먼저 올라가지 않게 합니다.',
    },
  },
  'hanging knee raises': {
    zh: {
      description: '1.双手抓住横杆悬垂，保持身体稳定，双腿自然伸直。\n\n2.缓慢将膝盖向胸部方向抬起。\n\n3.膝盖抬到最高点后，有控制地放下双腿并重复。\n\n4.整个过程保持缓慢，避免借助惯性摆动。',
      key_points: '1.保持身体稳定，避免借助摆动完成动作。\n\n2.抬膝时让骨盆向上卷起，增强腹肌收缩。\n\n3.悬垂时肩部保持主动发力，握力稳定。\n\n4.下放双腿时速度要慢，组间保持腹部张力。',
    },
    en: {
      description: '1.Grab the bar and hang with your body still and your legs straight.\n\n2.Slowly draw your knees up toward your chest.\n\n3.Once your knees are as high as possible, lower your legs with control and repeat.\n\n4.Keep the movement slow so you do not rely on momentum.',
      key_points: '1.Keep your body still and avoid using momentum or swinging.\n\n2.Curl your pelvis upward as your knees rise to create stronger abdominal contraction.\n\n3.Keep your shoulders active and grip stable while hanging from the bar.\n\n4.Lower your legs slowly and maintain tension in your abs between reps.',
    },
    ko: {
      description: '1.바를 잡고 몸을 안정적으로 유지한 채 다리를 편 상태로 매달립니다.\n\n2.무릎을 천천히 가슴 쪽으로 끌어올립니다.\n\n3.무릎을 최대한 높이 올린 뒤 다리를 천천히 내리고 반복합니다.\n\n4.반동을 쓰지 않도록 전체 동작을 천천히 수행합니다.',
      key_points: '1.몸을 고정하고 흔들림이나 반동을 사용하지 마세요.\n\n2.무릎을 올릴 때 골반을 말아 올려 복근 수축을 강화하세요.\n\n3.매달린 상태에서 어깨를 안정적으로 유지하고 그립을 단단히 잡으세요.\n\n4.다리를 천천히 내리며 반복 사이에도 복부 긴장을 유지하세요.',
    },
  },
}

const LANGUAGES = [
  { id: 'zh', label: '中文', short: '中', flagSrc: flagChina },
  { id: 'en', label: 'English', short: 'EN', flagSrc: flagUnitedStates },
  { id: 'ko', label: '한국어', short: '한', flagSrc: flagKorea },
]

const EXERCISE_DESCRIPTION_TRANSLATIONS = {
  zh: {
    '90/90 hamstring': ['仰卧，一条腿自然伸直。', '另一条腿髋关节和膝关节弯曲约 90 度，必要时可用双手辅助固定。', '将弯曲的腿向上伸直，在顶部短暂停顿后回到起始位置。', '重复 10-20 次，然后换另一侧。'],
    'alternating cable shoulder press': ['将绳索调到龙门架底部，并选择合适重量。', '握住把手，举到肩部高度，掌心朝前。', '保持头部和胸部上提，通过伸展肘部将一侧把手向头顶上方推起。', '顶部短暂停顿后回到起始位置，再换另一侧重复。'],
    'barbell rear delt row': ['双手宽握杠铃，掌心朝向身体，身体站直。', '膝盖微屈，从髋部前倾并保持背部自然弧度，让手臂在身体前方自然下垂；躯干接近平行地面后，将肘部向外打开。', '保持上臂与躯干接近垂直，将杠铃拉向上胸部，呼气并收缩肩后束。注意不要用肱二头肌主导发力，手臂只负责连接重量。', '吸气时缓慢回到起始位置。', '按建议次数重复。'],
    'bent over dumbbell rear delt raise with head on bench': ['双手各持一个哑铃，站在上斜凳前方。', '保持背部挺直并维持自然弧度，身体前倾直到额头轻触凳面，双臂自然下垂，掌心相对，躯干接近平行地面。', '保持躯干稳定，肘部微屈，将哑铃向身体两侧抬起，直到双臂与地面平行，抬起时呼气。避免摆动身体或把手臂向后甩。', '顶部收缩 1 秒后，缓慢将哑铃放回起始位置。', '按建议次数重复。'],
    'cable rear delt fly': ['将两侧滑轮调到合适高度，滑轮位置应高于头部，并选择合适重量。', '右手抓左侧把手，左手抓右侧把手，让绳索在身体前方交叉，进入起始姿势。', '保持手臂伸直或微屈，将双臂向后并向外打开，启动肩后束发力。', '动作末端短暂停顿，然后缓慢将把手送回起始位置。'],
    'cable rope rear-delt rows': ['像坐姿绳索划船一样坐在低位滑轮划船位。', '将绳索连接到滑轮，用正握抓住绳索，双臂伸直并与地面平行，肘部向外打开。', '保持下背部直立，髋部略向后，膝盖微屈，进入起始姿势。', '保持肘部抬高并向身体两侧打开，将绳索拉向上胸部或颈部下方，呼气并让肘部略过身体后侧。上臂应始终接近水平。', '吸气时缓慢回到手臂伸直、肩部向前拉伸的起始位置。', '按建议次数重复。'],
    'dumbbell one-arm upright row': ['单手握住哑铃站直，手臂在身体前方伸展，肘部微屈，背部保持挺直。哑铃应靠在大腿前方。', '另一只手可向侧方伸展、扶腰，或抓住固定物保持稳定。', '呼气时用侧三角肌带动哑铃向上提，哑铃贴近身体移动，直到接近下巴高度。肘部应始终高于前臂，躯干保持稳定，顶部停顿 1 秒。', '吸气时缓慢将哑铃下放回起始位置。', '按建议次数重复，然后换另一侧。'],
    'dumbbell raise': ['双手各持一个哑铃站直，双臂自然垂于身体两侧，肘部微屈，背部保持挺直。', '呼气时用侧三角肌发力，将哑铃沿身体两侧向上提，直到接近下巴高度。肘部带动动作并高于前臂，躯干保持稳定。', '吸气时缓慢将哑铃下放回起始位置。', '按建议次数重复。'],
    'face pull': ['面对高位滑轮，连接绳索或双把手，将重量直接拉向面部，同时将双手向两侧分开。', '全程保持上臂接近平行地面，感受肩后束和上背部收缩。'],
    'lying rear delt raise': ['双手各持一个哑铃，胸部朝下俯卧在平凳上。', '掌心相对保持中立握法，手臂伸直并让肘部微屈，进入起始姿势。', '呼气时将双臂向身体两侧抬起，直到肘部到达肩部高度、手臂接近平行地面。全程保持手臂与躯干接近垂直，顶部收缩 1 秒。', '吸气时缓慢将哑铃下放回起始位置。', '按建议次数重复。'],
    'reverse flyes': ['俯卧在上斜凳上，让胸部和腹部贴住凳面，双手各持哑铃，掌心相对。', '双臂在身体前方伸展，并与凳面角度接近垂直，双脚保持稳定。', '保持肘部微屈，呼气时以弧线将哑铃向两侧打开，尽量夹紧肩胛骨。', '抬到手臂与地面平行。', '感受肩后束收缩后，吸气并缓慢下放回起始位置。', '按建议次数重复。'],
    'reverse flyes with external rotation': ['俯卧在约 30 度的上斜凳上，让胸部和腹部贴住凳面。', '双手各持哑铃，掌心朝下，手臂在身体前方伸展，肘部微屈，脚尖稳定支撑。', '保持肘部微屈，呼气时以弧线将哑铃向两侧打开。', '抬起时让手腕外旋约 90 度，从掌心朝下变为掌心相对，并尽量夹紧肩胛骨。', '双臂抬到与头部接近同一高度。', '感受收缩后，吸气并缓慢下放回起始位置。', '按建议次数重复。'],
    'reverse machine flyes': ['调整器械把手到后方位置，选择合适重量，并调节座椅高度，使把手约在肩部高度。掌心向内握住把手。', '以半圆轨迹将双手向身体两侧并向后拉，收缩肩后束。', '全程保持手臂微屈，动作主要发生在肩关节。', '动作后端短暂停顿，然后缓慢回到起始位置。'],
    'seated bent-over rear delt raise': ['将一对哑铃放在平凳前方。', '坐在凳子末端，双腿并拢，哑铃位于小腿后方。', '从腰部前屈并保持背部挺直，拿起哑铃，掌心相对，进入起始姿势。', '保持躯干前倾且稳定，肘部微屈，将哑铃向身体两侧抬起，直到双臂平行地面，抬起时呼气。避免摆动躯干或把手臂向后甩。', '顶部收缩 1 秒后，缓慢下放哑铃回到起始位置。', '按建议次数重复。'],
    'shoulder circles': ['放松肩膀，双臂自然垂在身体两侧；如果坐姿训练，可将手放在大腿上。', '轻柔地让肩膀向前、向上、向后、向下绕环。', '反向绕环；可以左右肩交替，也可以双肩同时完成。'],
    'shoulder raise': ['双臂放松垂在身体两侧，将肩膀向耳朵方向上提。', '缓慢放下肩膀回到起始位置。'],
    'single dumbbell raise': ['双脚宽站距站立，双手握住一个哑铃的铃头，而不是握住把手，双臂伸直自然垂在腰部前方。', '保持手臂伸直，将重量抬到肩部以上，躯干和髋部保持稳定。', '回到起始位置并按建议次数重复。'],
    'sled reverse flye': ['将双把手连接到雪橇的绳索或链条上，并使用较轻重量。', '面对雪橇，向后退直到绳索有轻微张力，双手在腰部高度伸直握住把手，膝盖微屈，挺胸抬头。', '不要弯曲肘部，将把手向上并向外拉开，完成带有轻微外旋的反向飞鸟，掌心朝前。', '回到起始位置，向后退几步重新拉紧绳索。'],
    'smith machine one-arm upright row': ['将史密斯机杠铃调到大腿高度，并装上合适重量。', '宽握杠铃并解锁重量，移开非训练侧手臂，训练侧手臂伸直，身体站直，挺胸抬头。', '通过弯曲肘部开始动作，将上臂向上抬起，肘部朝外，直到上臂平行地面。', '短暂停顿后，将重量回到起始位置。', '完成目标次数后挂回杠铃。'],
    'standing low-pulley deltoid raise': ['站在低位滑轮右侧，用左手跨过身体抓住单手把手，采用正握，手臂放在身体前方。右手扶住器械以保持支撑和平衡。', '保持背部挺直，双脚与肩同宽，进入起始姿势。', '用左手带动把手从身体前方跨出并向外抬起，直到肩部高度，抬起时呼气。', '顶部感受收缩 1 秒，然后吸气并缓慢将把手放回起始位置。', '按建议次数重复。', '换另一侧手臂重复。'],
    'upright barbell row': ['用略窄于肩宽的正握抓住杠铃，让杠铃置于大腿上方，手臂伸直并保持肘部微屈，背部挺直。', '呼气时用肩部两侧发力提起杠铃，肘部向上向外抬起，杠铃贴近身体移动，直到接近下巴。肘部应带动动作，并始终高于前臂。', '吸气时缓慢将杠铃下放回起始位置。', '按建议次数重复。'],
    'barbell bench press - medium grip': ['平躺在卧推凳上，使用中等握距将杠铃从架上取下，手臂伸直保持在身体上方。', '吸气并缓慢下放杠铃，直到接触胸部中段。', '短暂停顿后呼气，用胸部发力将杠铃推回起始位置，顶部收缩胸部后再缓慢下放。', '按计划次数重复。', '完成后将杠铃放回架上。'],
    'barbell guillotine bench press': ['平躺在卧推凳上，使用中等握距将杠铃从架上取下，手臂伸直，让杠铃位于颈部上方。', '吸气时缓慢下放杠铃，直到接近颈部位置但不要碰撞身体。', '短暂停顿后呼气，用胸部发力将杠铃推回起始位置。', '顶部收缩胸部，然后按计划次数重复。', '完成后将杠铃稳稳放回架上。'],
    'barbell incline bench press - medium grip': ['仰卧在上斜凳上，使用中等握距将杠铃从架上取下，手臂伸直。', '吸气并缓慢下放杠铃，直到接近上胸部。', '短暂停顿后呼气，用胸部发力将杠铃推回起始位置，顶部收缩胸部后再缓慢下放。', '按计划次数重复。', '完成后将杠铃放回架上。'],
    'barbell shrug': ['双脚与肩同宽站立，双手正握杠铃置于身体前方。', '呼气时尽可能耸起肩膀，并在顶部保持收缩 1 秒。', '吸气时缓慢回到起始位置。', '按建议次数重复。'],
    'bench press - with bands': ['将弹力带固定在靠近头部一侧的卧推凳腿下。', '固定后握住两个把手，平躺在卧推凳上。', '双臂伸直，在肩宽位置将把手置于胸前。', '手腕向前旋转，使掌心朝外，进入起始姿势。', '缓慢下放把手，直到肘部约成 90 度，全程保持控制。', '呼气时用胸部发力将把手推起，顶部收缩胸部后再缓慢下放。', '按训练计划规定次数重复。'],
    'bent over low-pulley side lateral': ['选择合适重量，右手握住低位滑轮把手。', '从腰部前倾至躯干接近平行地面，膝盖微屈，另一只手扶住大腿。', '右肘微屈，将手臂向侧上方抬起，直到手臂与地面平行并接近耳朵方向。', '吸气时缓慢下放重量回到起始位置。', '完成建议次数后换另一侧重复。'],
    'bent-knee hip raise': ['平躺在地面上，双臂放在身体两侧。', '膝盖弯曲约 75 度，双脚离地。', '用下腹发力将膝盖向身体靠近，并卷动骨盆让髋部离地。', '顶部收缩腹部 1 秒，然后吸气并缓慢回到起始位置。', '按建议次数重复。'],
    'bosu ball cable crunch with side bends': ['将标准把手连接到龙门架两侧，并调到最低位置。', '把 Bosu 球放在龙门架前方中央。', '躺在 Bosu 球上，让下背部贴合球面，臀部靠近地面但不要接触。', '双手向后抓住两侧绳索把手。', '双脚宽站，双臂伸直放在身体前方，双手约在膝盖高度。', '保持手臂伸直，做卷腹动作抬起躯干。', '保持手臂稳定，缓慢回到起始位置。', '重复至力竭。', '力竭后保持腹部收紧，抬起躯干进入类似平板位置。', '双臂放到身体两侧并保持伸直，交替做侧屈去触碰脚跟。'],
    'cable crunch': ['跪在带绳索附件的高位滑轮下方。', '握住绳索并将双手拉到脸旁。', '髋部微屈，让重量轻微拉伸下背部，进入起始姿势。', '保持髋部稳定，收缩腹肌屈曲腰部，让肘部向大腿中部靠近。', '吸气时缓慢回到起始位置，并保持腹部持续张力。', '按建议次数重复。'],
    'cable incline triceps extension': ['仰卧在上斜凳上，背对带直杆附件的高位滑轮。', '用窄距正握抓住直杆，肘部靠近身体两侧。', '保持上臂稳定，收缩肱三头肌伸直手臂，并在收缩位停顿。', '缓慢回到起始位置。', '按建议次数重复。'],
    'cable lying triceps extension': ['平躺在卧推凳上，用窄距正握抓住低位滑轮直杆。', '手臂伸直，将直杆置于躯干上方，手臂与身体约成 90 度。', '保持上臂稳定并夹紧肘部，弯曲肘部下放直杆，直到接近额头。', '收缩肱三头肌，将直杆抬回起始位置。', '在收缩位停顿 1 秒，然后按建议次数重复。'],
    'cable reverse crunch': ['将脚踝绑带连接到低位滑轮，并在前方放好垫子。', '面向滑轮坐下，把绳索固定到脚踝。', '仰卧，抬起双腿并弯曲膝盖约 90 度，使腿和绳索对齐。', '双手放在头后，将膝盖向躯干方向收回，同时让髋部离地。', '短暂停顿后，缓慢放下髋部并让双腿回到 90 度起始位置。', '重复至力竭。'],
    'cable seated crunch': ['坐在平凳上，背对高位滑轮。', '双手握住绳索，掌心相对，将双手稳定放在肩上方。', '保持髋部稳定，屈曲腰部，让肘部向髋部靠近。', '吸气时缓慢回到初始位置。', '按建议次数重复。'],
    'cable shoulder press': ['将绳索调到龙门架底部，并选择合适重量。', '站在两侧立柱之间，握住把手并举到肩部高度，掌心朝前。', '保持头部和胸部上提，通过伸展肘部将把手推到头顶上方。', '顶部短暂停顿后回到起始位置并重复。'],
    'cable shrugs': ['用与肩同宽或稍宽的正握抓住低位滑轮直杆。', '靠近滑轮站直，双臂伸直在身体前方握住直杆。', '呼气时尽可能耸肩抬起直杆，顶部保持收缩 1 秒。', '将直杆下放回原位。', '按建议次数重复。'],
    'calf press on the leg press machine': ['坐在腿举机上，双脚以中等站距放在平台前方。', '解除安全杆，将平台推起至双腿伸直但不要锁死膝盖，然后把脚掌前部放在平台下缘，脚跟悬空。', '通过踝关节伸展抬高脚跟，收缩小腿，并保持膝盖稳定。', '吸气时缓慢下放脚跟，直到小腿被拉伸。', '按建议次数重复。'],
    'calf stretch elbows against wall': ['面对墙壁站立，距离墙几步远。', '身体前倾，用前臂支撑在墙上。', '尽量保持脚跟贴地，保持 10-20 秒；可调整与墙的距离改变难度。'],
    'calf stretch hands against wall': ['面对墙壁站立，双脚前后错开。', '身体前倾，双手扶墙，保持脚跟、髋部和头部在一条直线上。', '尽量保持后脚跟贴地，保持 10-20 秒后换边。'],
    'close-grip front lat pulldown': ['坐在下拉机上，调整膝垫以适合身高，固定身体。', '按规定握距抓住横杆，掌心朝前。', '双臂伸直握杆，躯干略向后倾约 30 度，挺胸并保持下背部自然弧度。', '呼气时将横杆下拉到上胸部，肩膀和上臂向下向后移动。', '在收缩位停顿后，缓慢让横杆回到起始位置，直到手臂伸直并拉伸背阔肌。', '按规定次数重复。'],
    'cross-body crunch': ['仰卧，膝盖弯曲约 60 度。', '双脚平放地面，双手轻放在头后。', '卷腹时让右肘和右肩跨过身体，同时左膝向左肩靠近，尝试用肘部接近膝盖。', '吸气时回到起始位置，然后换左肘和右膝重复。', '左右交替，直到完成规定次数。'],
    'decline barbell bench press': ['将双腿固定在下斜凳末端，并缓慢躺下。', '使用中等握距将杠铃从架上取下，手臂伸直，杠铃位于身体上方。', '吸气并缓慢下放杠铃，直到接近下胸部。', '短暂停顿后呼气，用胸部发力将杠铃推回起始位置。', '按规定次数重复。', '完成后将杠铃放回架上。'],
    'decline dumbbell bench press': ['将双腿固定在下斜凳末端，双手各持一个哑铃躺下，哑铃放在大腿上方。', '躺稳后将哑铃移到身体前方，保持肩宽。', '手腕向前旋转，使掌心朝外，进入起始姿势。', '呼气时缓慢将哑铃下放到身体两侧，全程保持控制。', '呼气时用胸部发力将哑铃推起，顶部收缩胸部后再缓慢下放。', '按训练计划规定次数重复。'],
    'dumbbell bench press': ['平躺在平凳上，双手各持一个哑铃，先放在大腿上。', '借助大腿将哑铃依次带到身体前方肩宽位置。', '手腕向前旋转，使掌心朝外，哑铃位于胸部两侧，上臂和前臂约成 90 度。', '呼气时用胸部发力将哑铃推起，顶部收缩胸部后缓慢下放。', '按训练计划规定次数重复。'],
    'dumbbell bench press with neutral grip': ['双手各持一个哑铃，仰卧在平凳上，双脚踩稳地面并收紧肩胛。', '保持中立握法，掌心相对，双臂伸直位于身体上方。', '弯曲肘部，将上臂下放到身体两侧，直到哑铃接近躯干。', '短暂停顿后伸展肘部，回到起始位置。'],
    'hammer grip incline db bench press': ['仰卧在上斜凳上，双手各持一个哑铃放在大腿上方，掌心相对。', '借助大腿将哑铃带到肩部两侧，保持锤式握法和稳定肩胛。', '呼气时用上胸发力将哑铃向上推起，顶部手臂伸直但不要锁死。', '吸气时有控制地下放哑铃到胸部两侧，保持肘部路径稳定。', '按计划次数重复。'],
    'incline dumbbell bench with palms facing in': ['仰卧在上斜凳上，双手各持一个哑铃，掌心相对。', '将哑铃带到肩部两侧，保持胸部上提、肩胛后收。', '呼气时以中立握法将哑铃推起，感受上胸部发力。', '吸气时缓慢下放，保持手腕、肘部和哑铃轨迹稳定。', '按计划次数重复。'],
    'machine bench press': ['坐到胸推机上，调节座椅和重量，让把手位于胸部两侧。', '背部贴稳靠垫，挺胸并握住把手，肘部略低于肩部。', '呼气时用胸部发力将把手向前推，直到手臂接近伸直。', '顶部短暂停顿后，吸气并缓慢让把手回到起始位置。', '按计划次数重复，结束时平稳放回重量。'],
    'one arm dumbbell bench press': ['仰卧在平凳上，一只手持哑铃放在胸部一侧，另一只手可扶住凳边保持平衡。', '双脚踩稳地面，收紧核心，避免身体向一侧旋转。', '呼气时用胸部发力将哑铃推起，顶部保持身体稳定。', '吸气时缓慢下放哑铃到胸部一侧。', '完成计划次数后换另一侧重复。'],
    'one-arm flat bench dumbbell flye': ['仰卧在平凳上，一只手持哑铃举在胸部上方，另一只手扶住凳边稳定身体。', '训练侧肘部保持微屈，手腕稳定，掌心朝内。', '吸气时让哑铃沿宽弧线向外下放，直到胸部有拉伸感。', '呼气时用胸部发力沿同一弧线将哑铃带回起始位置。', '完成计划次数后换另一侧重复。'],
    'smith machine bench press': ['将平凳放在史密斯机下方，调整杠铃高度并选择合适重量。', '平躺在凳上，使用略宽于肩宽的正握解锁杠铃，手臂伸直位于胸部上方。', '吸气时缓慢下放杠铃，直到接近胸部中段。', '呼气时用胸部发力将杠铃推回起始位置，顶部保持控制。', '按计划次数重复，结束后锁回杠铃。'],
    'smith machine incline bench press': ['将上斜凳放在史密斯机下方，调整杠铃高度并选择合适重量。', '仰卧在上斜凳上，握住杠铃并解锁，让杠铃位于上胸部上方。', '吸气时缓慢下放杠铃到上胸附近。', '呼气时用上胸和肩前束发力将杠铃推起。', '按计划次数重复，结束后锁回杠铃。'],
    'wide-grip barbell bench press': ['平躺在卧推凳上，双脚踩稳地面，使用宽握距将杠铃从架上取下。', '让杠铃位于胸部上方，肩胛后收并保持胸部上提。', '吸气时有控制地下放杠铃到胸部中段。', '呼气时用胸部发力将杠铃推回起始位置。', '按计划次数重复。'],
    'wide-grip decline barbell bench press': ['将双腿固定在下斜凳上，使用宽握距将杠铃从架上取下。', '保持核心收紧和肩胛稳定，让杠铃位于下胸部上方。', '吸气时缓慢下放杠铃到下胸附近。', '呼气时用胸部发力将杠铃推回起始位置。', '按计划次数重复，结束后将杠铃放回架上。'],
    'dumbbell seated one-leg calf raise': ['在离平凳约 30 厘米处放置一个垫块。', '坐在平凳上，将哑铃放在左大腿上方靠近膝盖的位置。', '将左脚前脚掌放在垫块上。', '呼气时尽可能抬高脚尖并收缩小腿，顶部停顿。', '缓慢回到起始位置，并尽可能向下拉伸。', '完成规定次数后换右腿重复。'],
    'flat bench cable flyes': ['将平凳放在两个低位滑轮之间，使躺下时胸部与滑轮对齐。', '平躺在凳上，双脚踩稳地面。', '让他人把两侧把手递到你手中，掌心向上握住。', '双臂在身体两侧伸展，肘部微屈，并在全程保持这个角度。', '以半圆轨迹将双臂向身体前方合拢，直到双手在顶部相遇，同时收缩胸部并呼气。', '缓慢回到起始位置。', '按建议次数重复。'],
    'front cable raise': ['在低位滑轮上选择重量，用左手握住单手把手。', '背对滑轮站立，手臂自然下垂，把手位于大腿前方。', '保持躯干稳定，将左臂向前抬起，肘部微屈，直到手臂略高于平行地面。', '吸气时缓慢下放手臂回到起始位置。', '完成规定次数后换右臂重复。'],
    'front dumbbell raise': ['拿起一对哑铃，身体站直，哑铃位于大腿前方。', '保持躯干稳定，将左侧哑铃向前抬起，肘部微屈，直到手臂略高于平行地面。', '缓慢放下左侧哑铃，同时抬起右侧哑铃。', '左右交替，直到每侧完成建议次数。'],
    'full range-of-motion lat pulldown': ['站立或坐在高凳上，交叉双手抓住连接到高位滑轮的两个把手，掌心朝前。', '保持挺胸和下背部轻微弧度，将把手向下拉，动作轨迹呈弧线；底部时旋转手掌使掌心相对。然后缓慢回到起始位置并重复。'],
    'hamstring-smr': ['坐姿，将双腿放在泡沫轴上，使泡沫轴位于大腿后侧。双手撑在身体两侧或后方支撑体重。', '用双手撑起髋部，将身体重量转移到一条腿的泡沫轴上，并放松被按摩腿的腘绳肌。', '从髋部下方向膝后方滚动，遇到紧张点时停留 10-30 秒，然后换另一条腿。'],
    'incline inner biceps curl': ['双手各持一个哑铃，仰卧在上斜凳上。', '双臂自然下垂在身体两侧，掌心朝外。', '呼气时将哑铃向外向上弯举，前臂与侧三角肌方向保持一致，直到哑铃到达肩部高度。', '顶部收缩后，吸气并沿相同路径缓慢下放。', '按建议次数重复。'],
    'knee/hip raise on parallel bars': ['将身体固定在垂直举腿凳上，前臂放在垫子上并握住把手。', '躯干保持挺直，下背部贴住靠垫，双腿向地面伸直。', '呼气时保持双腿伸展并向上抬起，直到大致平行地面，然后停顿 1 秒。', '吸气时缓慢回到起始位置。', '按建议次数重复。'],
    'kneeling cable crunch with alternating oblique twists': ['将绳索连接到高位滑轮，并在前方放好垫子。', '双手握住绳索，跪在距离龙门架约两英尺的位置。', '将绳索放在头后，双手靠近耳朵。', '保持双手位置不变，收缩腹肌向下卷腹，直到肘部接近膝盖。', '底部短暂停顿后，缓慢受控地回到起始位置。', '重复向下卷腹，到一半时开始将一侧肘部转向对侧膝盖。', '底部再次停顿，然后缓慢回到起始位置。', '换另一侧肘部向对侧膝盖重复。', '交替重复至力竭。'],
    'kneeling forearm stretch': ['跪在垫子上，双掌平放，手指朝向膝盖。', '保持手掌贴地，身体缓慢向后移动，直到手腕和前臂有拉伸感，保持 20-30 秒。'],
    'kneeling high pulley row': ['选择头顶上方滑轮的合适重量，连接绳索，跪在几英尺外，双臂伸直握住绳索。', '弯曲肘部并充分后收肩部，将绳索拉向上胸部，肘部向外。', '短暂停顿后，缓慢回到起始位置。'],
    'kneeling single-arm high pulley row': ['将单手把手连接到高位滑轮，并选择重量。', '跪在龙门架前方，一只手握住把手，手臂伸直。', '掌心朝前开始，弯曲肘部并后收肩胛，将重量拉向躯干，同时旋转手腕，使结束时掌心朝向自己。', '短暂停顿后回到起始位置。'],
    'leverage shoulder press': ['装上合适重量并按身高调节座椅，把手应位于肩部上方附近。', '通过伸展肘部将把手向上推起。', '顶部短暂停顿后，将重量回到略高于起始位置的位置，保持肌肉张力直到本组结束。'],
    'looking at ceiling': ['跪在地面上，双手握住脚跟。', '将臀部向上向前抬起，同时头部后仰看向天花板，让背部形成弧度。'],
    'machine shoulder (military) press': ['坐在肩推机上并选择合适重量。', '握住身体两侧把手，肘部弯曲并与躯干保持一致。', '呼气时推起把手，直到手臂充分伸展，并在顶部收缩 1 秒。', '吸气时缓慢下放把手回到起始位置。', '按建议次数重复。'],
    'monster walk': ['在双脚踝和双膝处各套一条弹力带，站到肩宽时应有明显张力。', '开始时左右脚交替向前迈小步。', '走几步后反向向后走回起点。'],
    'one arm lat pulldown': ['选择合适重量，调整膝垫帮助固定身体，用正握抓住把手。', '弯曲肘部，将把手向下拉，同时让肘部贴近身体。', '底部停顿后，缓慢将把手回到起始位置。', '多次重复时不要让重量完全回落，以保持目标肌肉张力。'],
    'one leg barbell squat': ['站在平凳前方约 2-3 英尺处，背对平凳，杠铃放在身体前方地面上。', '屈膝并用较宽正握将杠铃提起，直到可放在胸前。', '将杠铃举过头顶并放在颈后，一只脚向后放到平凳上，另一只脚在身体前方稳定支撑。', '吸气时缓慢下蹲，直到大腿接近平行地面。', '挺胸收髋并收缩股四头肌，呼气时站回起始位置。', '按建议次数重复。', '换腿重复动作。'],
    'one-arm side laterals': ['拿起一个哑铃，另一只手扶住稳定物体帮助保持平衡。', '身体站直，哑铃垂在身体一侧，掌心朝向身体。', '保持躯干稳定，将哑铃向侧方抬起，肘部微屈，直到手臂平行地面。', '吸气时缓慢下放哑铃回到起始位置。', '按建议次数重复。', '换另一只手重复。'],
    'physioball hip bridge': ['上背部靠在健身球上，髋部悬空，双脚平放地面。', '用臀部和腘绳肌发力伸展髋部，将髋部向上抬起形成桥式。', '顶部停顿后回到起始位置。'],
    'rear leg raises': ['双手和双膝撑在垫子上，头部看向前方，膝盖弯曲约 90 度。', '将一条腿向上向后伸展，膝关节和髋关节同时伸展。重复 5-10 次后换边。'],
    'rope straight-arm pulldown': ['将绳索连接到高位滑轮并选择重量，站在滑轮后方几步处，双脚前后站立，双手握住绳索。', '保持手臂伸直，通过肩部伸展将绳索下拉到大腿位置。', '底部停顿并收缩背阔肌。', '回到起始位置，但不要让重量完全回落到配重块上。'],
    'seated cable shoulder press': ['调整合适重量并坐下，握住把手，上臂约与身体成 90 度，挺胸抬头。', '通过伸展肘部开始动作，将把手在头顶上方合拢推起。', '顶部停顿后回到起始位置，并保持绳索张力。', '也可以背部离开靠垫，左右手交替完成。'],
    'seated dumbbell inner biceps curl': ['坐在平凳末端，双手各持一个哑铃，手臂自然下垂，肘部靠近躯干。', '旋转手掌，使掌心向内呈中立位。', '保持上臂稳定，将哑铃向外向上弯举，抬起时掌心逐渐向外旋转。', '只有前臂移动，直到肱二头肌完全收缩且哑铃到达肩部高度。', '吸气时缓慢将哑铃放回起始位置，并旋回中立握法。', '按建议次数重复。'],
    'seated good mornings': ['在深蹲架中放好箱子并调节安全销高度，站到杠铃下方，将杠铃放在肩后而不是斜方肌顶部。', '从架上取下杠铃，收紧下背部弧度，保持头部朝前，坐到箱子上进入起始姿势。', '保持杠铃稳定，尽可能从髋部向前折叠躯干。', '在安全销上方短暂停顿，然后反向回到躯干直立。'],
    'single leg glute bridge': ['仰卧在地面上，双脚踩地，膝盖弯曲。', '抬起一条腿，将膝盖拉向胸部。', '通过支撑腿脚跟发力，伸展髋部并将臀部抬离地面。', '尽可能伸展髋部，短暂停顿后回到起始位置。'],
    'single-leg high box squat': ['在架中放置箱子，并在箱子上方固定弹力带或绳索。', '站在箱子前方，踏上箱子并完全站直，另一条腿保持悬空，扶住弹力带保持平衡。', '同一条腿连续上下踏箱，然后换另一侧。'],
    'smith machine overhead shoulder press': ['将平凳放在史密斯机下方，并将杠铃调到坐下后手臂几乎伸直能触及的高度。', '高度合适后，坐在杠铃略后方，双脚固定，掌心朝前握住杠铃，解锁并推起至手臂伸直。', '吸气时缓慢下放杠铃，直到与下巴齐平。', '呼气时用肩部发力将杠铃推回起始位置。', '按建议次数重复。'],
    'smith machine stiff-legged deadlift': ['将史密斯机杠铃调到大腿中部高度，装好重量后用与肩同宽的正握抓住杠铃。', '手臂伸直并保持背部挺直，将杠铃提起，双脚以肩宽或更窄站距站立，膝盖微屈。', '保持膝盖稳定，从腰髋处前折，将杠铃下放到脚上方，直到腘绳肌有拉伸感。', '感到拉伸后伸展髋部和腰部，让躯干重新直立回到起始位置。', '按建议次数重复。'],
    'smith single-leg split squat': ['将平凳放在史密斯机后方约 2-3 英尺处，将杠铃调到适合身高的位置并放在肩后。', '双手握住杠铃两侧，解锁后用腿部发力并伸直躯干将杠铃抬离架子。', '一只脚放在杠铃下方略靠前，另一条腿向后伸展，将脚背放在凳子上。', '保持头部上抬和躯干直立，缓慢屈膝下蹲，直到前腿接近 90 度。', '呼气时主要用前脚脚跟蹬地，伸直腿部回到起始位置。', '按建议次数重复。', '换腿重复动作。'],
    'stiff leg barbell good morning': ['为了安全，最好在深蹲架内完成。将杠铃调到适合身高的位置，站到杠铃下方并放在肩后。', '双手握住杠铃两侧，用腿部发力并伸直躯干，将杠铃从架上取下。', '向后退离架子，双脚约肩宽站立，头部保持抬起，背部保持挺直。', '保持双腿稳定，吸气时从髋部折叠，让躯干前倾直到接近平行地面。', '呼气时抬起躯干回到起始位置。', '按建议次数重复。'],
    'straight-arm pulldown': ['抓住下拉机高位滑轮的宽杆，使用宽于肩宽的正握，并向后退约两步。', '从腰部前倾约 30 度，双臂在身体前方伸直，肘部微屈。', '保持手臂伸直，收缩背阔肌将横杆下拉到大腿两侧。', '保持手臂伸直，吸气时回到起始位置。', '按建议次数重复。'],
    'wide-grip lat pulldown': ['坐在下拉机上，调整膝垫固定身体。', '用宽握距正握抓住横杆。', '双臂伸直握杆，躯干略向后倾约 30 度，挺胸并保持下背部自然弧度。', '呼气时将横杆下拉至上胸部，肩膀和上臂向下向后移动。', '在收缩位停顿并夹紧肩胛，然后缓慢让横杆回到起始位置。', '按规定次数重复。'],
    'wrist circles': ['双脚与肩同宽站直，双臂向身体两侧抬起，直到完全伸直并与地面平行。', '除手腕外保持全身稳定，双手腕开始向前做圆周旋转。', '按建议次数重复。'],
    'wrist rotations with straight bar': ['双手握住杠铃，掌心朝下，双手约肩宽。', '双手交替伸展手腕，像卷报纸一样转动杠铃，来回交替直到力竭。', '反向屈曲手腕，朝相反方向卷动，继续交替直到力竭。'],
  },
  ko: {
    '90/90 hamstring': ['등을 대고 누워 한쪽 다리를 곧게 뻗습니다.', '다른 쪽 다리는 고관절과 무릎을 90도로 굽히고, 필요하면 손으로 다리를 잡아 보조합니다.', '다리를 위로 곧게 펴고 상단에서 잠시 멈춘 뒤 시작 자세로 돌아옵니다.', '10-20회 반복한 뒤 반대쪽 다리로 바꿉니다.'],
    'alternating cable shoulder press': ['케이블을 타워 하단으로 이동하고 적절한 중량을 선택합니다.', '케이블을 잡아 어깨 높이에 두고 손바닥은 앞을 향하게 합니다.', '머리와 가슴을 세운 상태로 팔꿈치를 펴며 한쪽을 머리 위로 밀어 올립니다.', '상단에서 잠시 멈춘 뒤 시작 자세로 돌아오고 반대쪽도 반복합니다.'],
    'barbell rear delt row': ['넓은 오버핸드 그립으로 바벨을 잡고 똑바로 섭니다.', '무릎을 살짝 굽히고 엉덩이에서 접어 등 자연스러운 아치를 유지합니다. 팔은 몸 앞에 늘어뜨리고, 몸통이 바닥과 평행해지면 팔꿈치를 몸 바깥쪽으로 벌립니다.', '상완이 몸통과 거의 수직이 되도록 유지하며 바벨을 윗가슴 쪽으로 당기고, 숨을 내쉬며 후면 삼각근을 조입니다. 이두근으로 당기지 말고 팔은 고리처럼 사용하세요.', '숨을 들이마시며 천천히 시작 자세로 돌아옵니다.', '권장 반복 횟수만큼 반복합니다.'],
    'bent over dumbbell rear delt raise with head on bench': ['양손에 덤벨을 들고 인클라인 벤치 앞에 섭니다.', '등을 곧게 유지하고 자연스러운 아치를 만든 상태로 앞으로 숙여 이마가 벤치에 닿게 합니다. 팔은 아래로 늘어뜨리고 손바닥은 서로 마주 보게 하며 몸통은 바닥과 거의 평행하게 둡니다.', '몸통을 고정하고 팔꿈치를 살짝 굽힌 채 덤벨을 양옆으로 들어 올려 팔이 바닥과 평행해질 때까지 올립니다. 들어 올릴 때 숨을 내쉬고, 몸통을 흔들거나 팔을 뒤로 보내지 마세요.', '상단에서 1초간 수축한 뒤 덤벨을 천천히 시작 자세로 내립니다.', '권장 반복 횟수만큼 반복합니다.'],
    'cable rear delt fly': ['양쪽 풀리를 적절한 높이로 조정하고 중량을 선택합니다. 풀리는 머리보다 위에 있어야 합니다.', '오른손으로 왼쪽 손잡이를, 왼손으로 오른쪽 손잡이를 잡아 몸 앞에서 교차시킵니다.', '팔을 곧게 또는 살짝 굽힌 상태로 유지하고, 팔을 뒤쪽과 바깥쪽으로 벌려 후면 삼각근으로 동작을 시작합니다.', '동작 끝에서 잠시 멈춘 뒤 손잡이를 천천히 시작 위치로 되돌립니다.'],
    'cable rope rear-delt rows': ['등 운동용 시티드 케이블 로우를 할 때와 같은 자세로 낮은 풀리 로우 스테이션에 앉습니다.', '풀리에 로프를 연결하고 오버핸드 그립으로 잡습니다. 팔은 펴고 바닥과 평행하게 두며 팔꿈치는 바깥쪽으로 벌립니다.', '허리를 세우고 엉덩이를 살짝 뒤로 빼 무릎을 조금 굽힌 시작 자세를 만듭니다.', '팔꿈치를 높게 유지하고 양옆으로 벌린 채 로프를 윗가슴 또는 목 아래쪽으로 당깁니다. 숨을 내쉬며 팔꿈치가 몸 뒤로 살짝 지나가게 하고, 상완은 동작 내내 수평에 가깝게 유지합니다.', '숨을 들이마시며 팔을 다시 펴고 어깨가 앞으로 늘어나는 시작 자세로 돌아옵니다.', '권장 반복 횟수만큼 반복합니다.'],
    'dumbbell one-arm upright row': ['한 손에 덤벨을 들고 똑바로 서며, 팔은 몸 앞에 펴고 팔꿈치는 살짝 굽힙니다. 등은 곧게 유지하고 덤벨은 허벅지 위에 둡니다.', '반대 손은 옆으로 펴거나 허리에 두거나 고정된 물체를 잡아 안정성을 유지합니다.', '숨을 내쉬며 측면 삼각근으로 덤벨을 들어 올립니다. 덤벨은 몸 가까이 이동하고 거의 턱 높이까지 올라갑니다. 팔꿈치가 항상 전완보다 높게 움직이도록 하고 몸통은 고정합니다.', '숨을 들이마시며 덤벨을 천천히 시작 자세로 내립니다.', '권장 반복 횟수만큼 반복한 뒤 팔을 바꿉니다.'],
    'dumbbell raise': ['양손에 덤벨을 들고 똑바로 서며, 팔은 몸 옆에 자연스럽게 두고 팔꿈치는 살짝 굽힙니다.', '숨을 내쉬며 측면 삼각근으로 덤벨을 몸 옆에서 위로 들어 올립니다. 덤벨이 턱 가까이 올 때까지 들어 올리고, 팔꿈치가 전완보다 높게 움직이도록 합니다.', '숨을 들이마시며 덤벨을 천천히 시작 자세로 내립니다.', '권장 반복 횟수만큼 반복합니다.'],
    'face pull': ['높은 풀리에 로프나 두 개의 손잡이를 연결하고 마주 섭니다. 중량을 얼굴 쪽으로 직접 당기면서 양손을 바깥쪽으로 벌립니다.', '상완을 바닥과 거의 평행하게 유지하고 후면 삼각근과 상부 등 수축을 느끼세요.'],
    'lying rear delt raise': ['양손에 덤벨을 들고 가슴이 아래를 향하게 평평한 벤치에 엎드립니다.', '손바닥이 몸통을 향하는 중립 그립을 유지하고 팔을 펴되 팔꿈치는 살짝 굽혀 시작 자세를 만듭니다.', '숨을 내쉬며 팔꿈치가 어깨 높이에 오고 팔이 바닥과 거의 평행해질 때까지 양팔을 옆으로 들어 올립니다. 팔은 동작 내내 몸통과 거의 수직으로 유지하고 상단에서 1초간 수축합니다.', '숨을 들이마시며 덤벨을 천천히 시작 자세로 내립니다.', '권장 반복 횟수만큼 반복합니다.'],
    'reverse flyes': ['인클라인 벤치에 엎드려 가슴과 복부를 벤치에 붙이고, 양손에 덤벨을 들며 손바닥은 서로 마주 보게 합니다.', '팔을 몸 앞쪽으로 뻗어 벤치 각도와 거의 수직이 되게 하고 다리는 안정적으로 고정합니다.', '팔꿈치를 살짝 굽힌 상태로 숨을 내쉬며 덤벨을 양옆으로 아치 형태로 벌립니다. 견갑골을 조이는 데 집중하세요.', '팔이 바닥과 평행해질 때까지 들어 올립니다.', '수축을 느낀 뒤 숨을 들이마시며 덤벨을 천천히 시작 자세로 내립니다.', '권장 반복 횟수만큼 반복합니다.'],
    'reverse flyes with external rotation': ['30도 정도로 세운 인클라인 벤치에 엎드려 가슴과 복부를 벤치에 붙입니다.', '양손에 덤벨을 들고 손바닥은 바닥을 향하게 합니다. 팔은 몸 앞쪽으로 뻗고 팔꿈치는 살짝 굽히며 발끝으로 몸을 안정시킵니다.', '팔꿈치의 살짝 굽힌 각도를 유지하고 숨을 내쉬며 덤벨을 양옆으로 아치 형태로 벌립니다.', '중량을 들어 올리며 손목을 약 90도 외회전하여 손바닥이 아래를 향한 그립에서 서로 마주 보는 그립으로 바꿉니다. 견갑골을 조이세요.', '팔을 머리 높이와 비슷한 위치까지 들어 올립니다.', '수축을 느낀 뒤 숨을 들이마시며 천천히 시작 자세로 내립니다.', '권장 반복 횟수만큼 반복합니다.'],
    'reverse machine flyes': ['기구 손잡이를 뒤쪽 위치로 조정하고 적절한 중량을 선택합니다. 손잡이가 어깨 높이에 오도록 좌석을 맞춘 뒤 손바닥이 안쪽을 향하게 잡습니다.', '반원 궤적으로 손을 양옆과 뒤쪽으로 당기며 후면 삼각근을 수축합니다.', '동작 내내 팔은 살짝 굽히고 움직임은 주로 어깨 관절에서 일어나게 합니다.', '후방 지점에서 잠시 멈춘 뒤 중량을 천천히 시작 자세로 되돌립니다.'],
    'seated bent-over rear delt raise': ['덤벨 한 쌍을 평평한 벤치 앞에 둡니다.', '벤치 끝에 앉아 다리를 모으고 덤벨은 종아리 뒤쪽에 둡니다.', '허리를 접고 등을 곧게 유지하며 덤벨을 들어 올립니다. 손바닥은 서로 마주 보게 합니다.', '몸통을 앞으로 숙인 채 고정하고 팔꿈치를 살짝 굽혀 덤벨을 양옆으로 들어 올립니다. 팔이 바닥과 평행해질 때 숨을 내쉬고, 몸통을 흔들거나 팔을 뒤로 보내지 마세요.', '상단에서 1초간 수축한 뒤 덤벨을 천천히 시작 자세로 내립니다.', '권장 반복 횟수만큼 반복합니다.'],
    'shoulder circles': ['어깨를 편하게 풀고 팔을 몸 옆에 느슨하게 둡니다. 앉아서 할 때는 손을 허벅지 위에 둘 수 있습니다.', '어깨를 앞으로, 위로, 뒤로, 아래로 부드럽게 돌립니다.', '반대 방향으로도 돌립니다. 양쪽 어깨를 번갈아 하거나 동시에 할 수 있습니다.'],
    'shoulder raise': ['팔을 몸 옆에 편하게 두고 어깨를 귀 쪽으로 들어 올립니다.', '어깨를 천천히 내려 시작 자세로 돌아옵니다.'],
    'single dumbbell raise': ['발을 넓게 벌리고 서서 덤벨 손잡이가 아니라 덤벨 머리 부분을 양손으로 잡습니다. 팔은 펴서 허리 앞에 늘어뜨립니다.', '팔을 편 상태로 중량을 어깨 높이 이상까지 들어 올립니다. 몸통과 엉덩이는 동작 내내 고정합니다.', '시작 자세로 돌아가 권장 반복 횟수만큼 반복합니다.'],
    'sled reverse flye': ['로프나 체인으로 연결된 썰매에 두 개의 손잡이를 달고 가벼운 중량을 싣습니다.', '썰매를 마주 보고 뒤로 물러나 줄에 약간의 장력을 만듭니다. 양손으로 허리 높이에서 손잡이를 잡고 팔을 펴며, 무릎은 살짝 굽히고 가슴과 머리를 세웁니다.', '팔꿈치를 굽히지 않고 손잡이를 위쪽과 바깥쪽으로 당겨 약간의 외회전이 있는 리버스 플라이를 수행합니다. 손바닥은 앞을 향하게 합니다.', '시작 자세로 돌아가고 몇 걸음 뒤로 물러나 줄의 느슨함을 제거합니다.'],
    'smith machine one-arm upright row': ['스미스 머신 바를 허벅지 높이에 두고 적절한 중량을 올립니다.', '넓은 그립으로 바를 잡고 잠금을 풀어 중량을 든 뒤, 반대 손은 바에서 뗍니다. 팔을 편 상태로 몸을 곧게 세우고 머리와 가슴을 듭니다.', '팔꿈치를 굽혀 동작을 시작하고 상완을 위로 들어 올립니다. 팔꿈치는 바깥쪽을 향하고 상완이 바닥과 평행해질 때까지 올립니다.', '잠시 멈춘 뒤 중량을 시작 자세로 되돌립니다.', '목표 반복 횟수를 마친 뒤 훅에 바를 걸어 마무리합니다.'],
    'standing low-pulley deltoid raise': ['낮은 풀리 오른쪽에 서서 왼손을 몸 앞으로 가로질러 단일 손잡이를 오버핸드 그립으로 잡습니다. 오른손은 기구를 잡아 지지와 균형을 유지합니다.', '등을 곧게 세우고 발은 어깨너비로 벌려 시작 자세를 만듭니다.', '왼손으로 손잡이를 몸 앞에서 바깥쪽으로 들어 올려 어깨 높이까지 올리며 숨을 내쉽니다.', '상단에서 1초간 수축을 느낀 뒤 숨을 들이마시며 손잡이를 천천히 시작 자세로 내립니다.', '권장 반복 횟수만큼 반복합니다.', '팔을 바꿔 반복합니다.'],
    'upright barbell row': ['어깨너비보다 약간 좁은 오버핸드 그립으로 바벨을 잡고, 바를 허벅지 위에 둡니다. 팔은 펴고 팔꿈치는 살짝 굽히며 등은 곧게 유지합니다.', '숨을 내쉬며 어깨 옆쪽으로 바를 들어 올립니다. 팔꿈치를 위와 바깥쪽으로 올리고 바는 몸 가까이 지나가게 하여 턱 가까이까지 올립니다. 팔꿈치가 동작을 이끌고 항상 전완보다 높게 유지되어야 합니다.', '숨을 들이마시며 바벨을 천천히 시작 자세로 내립니다.', '권장 반복 횟수만큼 반복합니다.'],
    'barbell bench press - medium grip': ['평평한 벤치에 누워 중간 너비 그립으로 바벨을 랙에서 들어 올리고 팔을 펴서 몸 위에 둡니다.', '시작 자세에서 숨을 들이마시며 바가 가슴 중앙에 닿을 때까지 천천히 내립니다.', '잠시 멈춘 뒤 숨을 내쉬며 가슴 근육으로 바를 시작 자세까지 밀어 올립니다.', '정해진 반복 횟수만큼 반복합니다.', '완료 후 바벨을 랙에 다시 올립니다.'],
    'barbell guillotine bench press': ['평평한 벤치에 누워 중간 너비 그립으로 바벨을 랙에서 들어 올리고 팔을 펴서 바가 목 위에 오게 합니다.', '숨을 들이마시며 바를 목 가까이까지 천천히 내리되 몸에 튕기지 않습니다.', '잠시 멈춘 뒤 숨을 내쉬며 가슴 근육으로 바를 시작 자세까지 밀어 올립니다.', '상단에서 가슴을 조이고 계획된 반복 횟수만큼 반복합니다.', '완료 후 바벨을 안정적으로 랙에 올립니다.'],
    'barbell incline bench press - medium grip': ['인클라인 벤치에 누워 중간 너비 그립으로 바벨을 랙에서 들어 올립니다.', '숨을 들이마시며 바가 윗가슴에 가까워질 때까지 천천히 내립니다.', '잠시 멈춘 뒤 숨을 내쉬며 가슴 근육으로 바를 시작 자세까지 밀어 올립니다.', '정해진 반복 횟수만큼 반복합니다.', '완료 후 바벨을 랙에 다시 올립니다.'],
    'barbell shrug': ['발을 어깨너비로 벌리고 서서 손바닥이 허벅지를 향하게 바벨을 몸 앞에 잡습니다.', '숨을 내쉬며 어깨를 최대한 위로 올리고 상단에서 1초간 수축합니다.', '숨을 들이마시며 천천히 시작 자세로 돌아옵니다.', '권장 반복 횟수만큼 반복합니다.'],
    'bench press - with bands': ['머리 쪽에 가까운 벤치 다리 아래에 밴드를 단단히 고정합니다.', '밴드가 고정되면 양쪽 손잡이를 잡고 벤치에 눕습니다.', '팔을 펴서 손잡이를 어깨너비로 몸 앞에 둡니다.', '손목을 앞으로 돌려 손바닥이 몸에서 멀어지게 하며 시작 자세를 만듭니다.', '팔꿈치가 약 90도가 될 때까지 손잡이를 천천히 내리고 전 구간을 통제합니다.', '숨을 내쉬며 가슴 근육으로 손잡이를 밀어 올리고, 상단에서 가슴을 조인 뒤 천천히 내립니다.', '훈련 계획의 정해진 반복 횟수만큼 반복합니다.'],
    'bent over low-pulley side lateral': ['중량을 선택하고 오른손으로 낮은 풀리 손잡이를 잡습니다.', '허리를 접어 몸통이 바닥과 거의 평행해질 때까지 숙이고, 다리는 살짝 굽힙니다.', '오른쪽 팔꿈치를 살짝 굽힌 채 팔이 바닥과 평행하고 귀와 같은 선에 올 때까지 옆으로 들어 올립니다.', '숨을 들이마시며 중량을 천천히 시작 자세로 내립니다.', '권장 반복 횟수를 마친 뒤 반대쪽 팔로 반복합니다.'],
    'bent-knee hip raise': ['바닥에 등을 대고 누워 팔을 몸 옆에 둡니다.', '무릎을 약 75도로 굽히고 발을 바닥에서 살짝 들어 올립니다.', '하복부를 사용해 무릎을 몸쪽으로 당기며 골반을 말아 올려 엉덩이를 바닥에서 띄웁니다.', '상단에서 복근을 1초간 조인 뒤 숨을 들이마시며 천천히 시작 자세로 돌아옵니다.', '권장 반복 횟수만큼 반복합니다.'],
    'bosu ball cable crunch with side bends': ['케이블 머신 양쪽에 표준 손잡이를 연결하고 가장 낮은 위치로 조정합니다.', 'Bosu 볼을 케이블 머신 앞 중앙에 둡니다.', '허리 아래쪽이 볼을 감싸도록 Bosu 볼 위에 눕고 엉덩이는 바닥에 닿지 않게 가깝게 둡니다.', '양손을 뒤로 뻗어 각각의 케이블 손잡이를 잡습니다.', '발을 넓게 벌리고 팔을 무릎 사이 앞으로 곧게 뻗습니다.', '팔을 곧게 유지한 채 복근을 말아 올리며 몸통을 들어 올립니다.', '팔의 고정 자세를 유지하고 천천히 시작 자세로 내려갑니다.', '같은 동작을 실패 지점까지 반복합니다.', '실패 지점에 도달하면 복근을 조이고 몸통을 플랭크 자세처럼 들어 올립니다.', '팔을 몸 옆으로 내리고 곧게 유지한 채 좌우로 몸을 굽혀 발뒤꿈치를 향해 움직입니다.'],
    'cable crunch': ['로프가 달린 높은 풀리 아래에 무릎을 꿇습니다.', '로프를 잡고 손이 얼굴 옆에 오도록 내립니다.', '엉덩이를 살짝 굽히고 중량이 허리를 약간 늘리게 하여 시작 자세를 만듭니다.', '엉덩이를 고정한 채 복근을 수축해 허리를 굽히고 팔꿈치가 허벅지 중앙 쪽으로 이동하게 합니다.', '숨을 들이마시며 천천히 시작 자세로 돌아오고 복근 긴장을 유지합니다.', '권장 반복 횟수만큼 반복합니다.'],
    'cable incline triceps extension': ['직선 바가 달린 높은 풀리 머신을 등지고 인클라인 벤치에 눕습니다.', '좁은 오버핸드 그립으로 바를 머리 위에서 잡고 팔꿈치는 몸 옆에 가깝게 둡니다.', '상완을 고정한 채 삼두근을 수축하며 팔을 펴고, 수축 지점에서 잠시 멈춥니다.', '천천히 시작 자세로 돌아옵니다.', '권장 반복 횟수만큼 반복합니다.'],
    'cable lying triceps extension': ['평평한 벤치에 누워 낮은 풀리의 직선 바를 좁은 오버핸드 그립으로 잡습니다.', '팔을 편 상태로 바를 몸통 위에 두어 팔과 몸통이 약 90도를 이루게 합니다.', '상완을 고정하고 팔꿈치를 모은 채 팔꿈치를 굽혀 바가 이마에 가깝게 내려오게 합니다.', '삼두근을 수축하며 바를 시작 자세로 들어 올립니다.', '수축 지점에서 1초간 멈춘 뒤 권장 반복 횟수만큼 반복합니다.'],
    'cable reverse crunch': ['발목 스트랩을 낮은 풀리 케이블에 연결하고 앞쪽 바닥에 매트를 둡니다.', '발이 풀리를 향하게 앉아 케이블을 발목에 고정합니다.', '누워서 다리를 올리고 무릎을 90도로 굽혀 다리와 케이블이 일직선이 되게 합니다.', '손을 머리 뒤에 두고 무릎을 몸통 쪽으로 당기며 엉덩이를 바닥에서 들어 올립니다.', '잠시 멈춘 뒤 천천히 엉덩이를 내리고 다리를 90도 시작 자세로 되돌립니다.', '같은 동작을 실패 지점까지 반복합니다.'],
    'cable seated crunch': ['높은 풀리를 등지고 평평한 벤치에 앉습니다.', '양손으로 로프를 잡고 손을 양쪽 어깨 위에 안정적으로 둡니다.', '엉덩이를 고정한 채 허리를 굽혀 팔꿈치가 엉덩이 쪽으로 이동하게 합니다.', '숨을 들이마시며 천천히 처음 자세로 돌아옵니다.', '권장 반복 횟수만큼 반복합니다.'],
    'cable shoulder press': ['케이블을 타워 하단으로 이동하고 적절한 중량을 선택합니다.', '양쪽 기둥 사이에 서서 손잡이를 잡아 어깨 높이에 두고 손바닥은 앞을 향하게 합니다.', '머리와 가슴을 세우고 팔꿈치를 펴며 손잡이를 머리 위로 밀어 올립니다.', '상단에서 잠시 멈춘 뒤 시작 자세로 돌아와 반복합니다.'],
    'cable shrugs': ['낮은 풀리에 연결된 케이블 바를 어깨너비 또는 약간 넓은 오버핸드 그립으로 잡습니다.', '풀리 가까이에 똑바로 서서 팔을 몸 앞에 편 상태로 바를 잡습니다.', '숨을 내쉬며 어깨를 최대한 위로 올리고 상단에서 1초간 수축합니다.', '바를 원래 위치로 내립니다.', '권장 반복 횟수만큼 반복합니다.'],
    'calf press on the leg press machine': ['레그 프레스 머신에 앉아 발을 플랫폼 중앙에 어깨너비로 둡니다.', '안전바를 풀고 무릎을 잠그지 않은 채 다리가 펴질 때까지 플랫폼을 밀어 올린 뒤 발 앞쪽을 플랫폼 아래쪽에 놓고 뒤꿈치는 밖으로 빼둡니다.', '무릎을 고정한 채 발목을 펴서 뒤꿈치를 들어 올리고 종아리를 수축합니다.', '숨을 들이마시며 뒤꿈치를 천천히 내려 종아리를 늘립니다.', '권장 반복 횟수만큼 반복합니다.'],
    'calf stretch elbows against wall': ['벽을 마주 보고 몇 걸음 떨어져 섭니다.', '전완을 벽에 대고 몸을 벽 쪽으로 기울입니다.', '뒤꿈치가 바닥에 닿도록 유지하며 10-20초 버팁니다. 벽과의 거리를 조절해 난이도를 바꿀 수 있습니다.'],
    'calf stretch hands against wall': ['벽을 마주 보고 서서 한 발을 앞으로 둔 스태거드 자세를 취합니다.', '앞으로 기대어 손을 벽에 대고 뒤꿈치, 엉덩이, 머리가 일직선이 되게 합니다.', '뒤꿈치가 바닥에 닿도록 유지하며 10-20초 버틴 뒤 반대쪽으로 바꿉니다.'],
    'close-grip front lat pulldown': ['상단 풀리에 넓은 바가 달린 랫풀다운 머신에 앉고, 무릎 패드를 키에 맞게 조절합니다.', '정해진 그립으로 손바닥이 앞을 향하게 바를 잡습니다.', '팔을 앞으로 편 상태에서 바를 잡고 몸통을 약 30도 뒤로 기울이며 가슴을 내밉니다.', '숨을 내쉬며 어깨와 상완을 아래와 뒤로 당겨 바가 윗가슴에 닿을 때까지 내립니다.', '수축 지점에서 잠시 멈춘 뒤 어깨뼈를 조이며 팔이 완전히 펴질 때까지 바를 천천히 올립니다.', '정해진 반복 횟수만큼 반복합니다.'],
    'cross-body crunch': ['등을 대고 누워 무릎을 약 60도로 굽힙니다.', '발을 바닥에 붙이고 손을 머리 뒤에 가볍게 둡니다.', '몸을 말아 올리며 오른쪽 팔꿈치와 어깨를 몸 건너편으로 가져가고 동시에 왼쪽 무릎을 왼쪽 어깨 쪽으로 당깁니다.', '숨을 들이마시며 시작 자세로 돌아간 뒤 왼쪽 팔꿈치와 오른쪽 무릎으로 반복합니다.', '정해진 반복 횟수를 마칠 때까지 좌우로 번갈아 수행합니다.'],
    'decline barbell bench press': ['디클라인 벤치 끝에 다리를 고정하고 천천히 벤치에 눕습니다.', '중간 너비 그립으로 바를 랙에서 들어 올려 팔을 편 상태로 몸 위에 둡니다.', '숨을 들이마시며 바가 아랫가슴에 가까워질 때까지 천천히 내립니다.', '잠시 멈춘 뒤 숨을 내쉬며 가슴 근육으로 바를 시작 자세까지 밀어 올립니다.', '정해진 반복 횟수만큼 반복합니다.', '완료 후 바를 랙에 다시 올립니다.'],
    'decline dumbbell bench press': ['디클라인 벤치 끝에 다리를 고정하고 양손에 덤벨을 든 채 눕습니다.', '누운 뒤 덤벨을 몸 앞 어깨너비 위치로 옮깁니다.', '손목을 앞으로 돌려 손바닥이 몸에서 멀어지게 하여 시작 자세를 만듭니다.', '숨을 내쉬며 덤벨을 몸 옆으로 천천히 내리고 전 구간을 통제합니다.', '숨을 내쉬며 가슴 근육으로 덤벨을 밀어 올리고 상단에서 가슴을 조인 뒤 천천히 내립니다.', '훈련 계획의 정해진 반복 횟수만큼 반복합니다.'],
    'dumbbell bench press': ['평평한 벤치에 누워 양손에 덤벨을 들고 허벅지 위에 둡니다.', '허벅지의 도움으로 덤벨을 하나씩 들어 어깨너비로 몸 앞에 둡니다.', '손목을 앞으로 돌려 손바닥이 몸에서 멀어지게 하고, 덤벨은 가슴 양옆에 둡니다.', '숨을 내쉬며 가슴으로 덤벨을 밀어 올리고 상단에서 가슴을 조인 뒤 천천히 내립니다.', '훈련 계획의 정해진 반복 횟수만큼 반복합니다.'],
    'dumbbell bench press with neutral grip': ['양손에 덤벨을 들고 평평한 벤치에 눕습니다. 발은 바닥에 붙이고 견갑골은 모읍니다.', '손바닥이 서로 마주 보는 중립 그립을 유지하고 팔을 몸 위로 곧게 폅니다.', '팔꿈치를 굽혀 상완을 몸 옆으로 내리고 덤벨이 몸통 가까이 올 때까지 내려갑니다.', '잠시 멈춘 뒤 팔꿈치를 펴서 시작 자세로 돌아옵니다.'],
    'hammer grip incline db bench press': ['인클라인 벤치에 누워 양손에 덤벨을 들고 허벅지 위에 둡니다. 손바닥은 서로 마주 보게 합니다.', '허벅지의 도움으로 덤벨을 어깨 양옆으로 올리고 해머 그립과 안정된 견갑을 유지합니다.', '숨을 내쉬며 윗가슴으로 덤벨을 밀어 올리고 팔은 펴되 잠그지 않습니다.', '숨을 들이마시며 덤벨을 가슴 양옆으로 천천히 내리고 팔꿈치 경로를 안정적으로 유지합니다.', '계획된 반복 횟수만큼 반복합니다.'],
    'incline dumbbell bench with palms facing in': ['인클라인 벤치에 누워 양손에 덤벨을 들고 손바닥이 서로 마주 보게 합니다.', '덤벨을 어깨 양옆으로 올리고 가슴을 세우며 견갑을 뒤로 모읍니다.', '숨을 내쉬며 중립 그립으로 덤벨을 밀어 올리고 윗가슴 수축을 느낍니다.', '숨을 들이마시며 천천히 내리고 손목, 팔꿈치, 덤벨 경로를 안정적으로 유지합니다.', '계획된 반복 횟수만큼 반복합니다.'],
    'machine bench press': ['체스트 프레스 머신에 앉아 좌석과 중량을 조절해 손잡이가 가슴 양옆에 오게 합니다.', '등을 패드에 붙이고 가슴을 세운 뒤 손잡이를 잡습니다. 팔꿈치는 어깨보다 약간 낮게 둡니다.', '숨을 내쉬며 가슴 근육으로 손잡이를 앞으로 밀어 팔이 거의 펴질 때까지 진행합니다.', '상단에서 잠시 멈춘 뒤 숨을 들이마시며 손잡이를 천천히 시작 위치로 되돌립니다.', '계획된 반복 횟수만큼 반복하고 끝날 때 중량을 부드럽게 내려놓습니다.'],
    'one arm dumbbell bench press': ['평평한 벤치에 누워 한 손에 덤벨을 들고 가슴 한쪽에 둡니다. 다른 손은 벤치 가장자리를 잡아 균형을 잡을 수 있습니다.', '발을 바닥에 단단히 두고 코어를 조여 몸이 한쪽으로 회전하지 않게 합니다.', '숨을 내쉬며 가슴으로 덤벨을 밀어 올리고 상단에서도 몸을 안정적으로 유지합니다.', '숨을 들이마시며 덤벨을 가슴 한쪽으로 천천히 내립니다.', '계획된 반복 횟수를 마친 뒤 반대쪽으로 반복합니다.'],
    'one-arm flat bench dumbbell flye': ['평평한 벤치에 누워 한 손에 덤벨을 들고 가슴 위로 올립니다. 다른 손은 벤치 가장자리를 잡아 몸을 안정시킵니다.', '운동하는 팔의 팔꿈치는 살짝 굽히고 손목은 안정적으로 유지하며 손바닥은 안쪽을 향합니다.', '숨을 들이마시며 덤벨을 넓은 호를 그리듯 바깥쪽으로 내려 가슴이 늘어나는 느낌을 받습니다.', '숨을 내쉬며 가슴으로 같은 호를 따라 덤벨을 시작 위치로 되돌립니다.', '계획된 반복 횟수를 마친 뒤 반대쪽으로 반복합니다.'],
    'smith machine bench press': ['스미스 머신 아래에 평평한 벤치를 놓고 바 높이와 중량을 조절합니다.', '벤치에 누워 어깨너비보다 약간 넓은 오버핸드 그립으로 바를 풀고 팔을 펴서 바가 가슴 위에 오게 합니다.', '숨을 들이마시며 바를 가슴 중앙 가까이까지 천천히 내립니다.', '숨을 내쉬며 가슴 근육으로 바를 시작 자세까지 밀어 올리고 상단에서 통제합니다.', '계획된 반복 횟수만큼 반복한 뒤 바를 다시 잠급니다.'],
    'smith machine incline bench press': ['스미스 머신 아래에 인클라인 벤치를 놓고 바 높이와 중량을 조절합니다.', '인클라인 벤치에 누워 바를 잡고 잠금을 풀어 바가 윗가슴 위에 오게 합니다.', '숨을 들이마시며 바를 윗가슴 가까이까지 천천히 내립니다.', '숨을 내쉬며 윗가슴과 전면 삼각근으로 바를 밀어 올립니다.', '계획된 반복 횟수만큼 반복한 뒤 바를 다시 잠급니다.'],
    'wide-grip barbell bench press': ['평평한 벤치에 누워 발을 바닥에 고정하고 넓은 그립으로 바벨을 랙에서 들어 올립니다.', '바벨을 가슴 위에 두고 견갑을 뒤로 모으며 가슴을 세웁니다.', '숨을 들이마시며 바벨을 가슴 중앙까지 통제하며 내립니다.', '숨을 내쉬며 가슴 근육으로 바벨을 시작 자세까지 밀어 올립니다.', '계획된 반복 횟수만큼 반복합니다.'],
    'wide-grip decline barbell bench press': ['디클라인 벤치에 다리를 고정하고 넓은 그립으로 바벨을 랙에서 들어 올립니다.', '코어를 조이고 견갑을 안정시켜 바벨이 아랫가슴 위에 오게 합니다.', '숨을 들이마시며 바벨을 아랫가슴 가까이까지 천천히 내립니다.', '숨을 내쉬며 가슴 근육으로 바벨을 시작 자세까지 밀어 올립니다.', '계획된 반복 횟수만큼 반복하고 완료 후 바벨을 랙에 올립니다.'],
    'dumbbell seated one-leg calf raise': ['평평한 벤치에서 약 30cm 떨어진 바닥에 블록을 둡니다.', '벤치에 앉아 덤벨을 왼쪽 허벅지 위, 무릎 위쪽에 둡니다.', '왼쪽 발 앞부분을 블록 위에 둡니다.', '숨을 내쉬며 발끝을 최대한 높이 들어 종아리를 수축하고 상단에서 잠시 멈춥니다.', '천천히 시작 자세로 돌아가며 가능한 만큼 아래로 늘립니다.', '정해진 반복 횟수를 마친 뒤 오른쪽 다리로 반복합니다.'],
    'flat bench cable flyes': ['평평한 벤치를 두 개의 낮은 풀리 사이에 배치하여 누웠을 때 가슴이 케이블 풀리와 일직선이 되게 합니다.', '벤치에 평평하게 눕고 발을 바닥에 둡니다.', '다른 사람이 양손에 손잡이를 건네주면 손바닥이 위를 향하게 잡습니다.', '팔을 몸 옆으로 뻗고 팔꿈치를 살짝 굽힙니다. 이 굽힘은 동작 내내 유지합니다.', '반원 경로로 팔을 몸 앞쪽으로 모아 양손이 상단에서 만날 때까지 당기고, 가슴을 조이며 숨을 내쉽니다.', '천천히 시작 자세로 돌아옵니다.', '권장 반복 횟수만큼 반복합니다.'],
    'front cable raise': ['낮은 풀리 머신에서 중량을 선택하고 왼손으로 단일 손잡이를 잡습니다.', '풀리를 등지고 서서 손잡이가 허벅지 앞에 오도록 팔을 아래로 폅니다.', '몸통을 고정한 채 왼팔을 앞쪽으로 들어 올리고 팔꿈치는 살짝 굽힌 상태를 유지합니다.', '숨을 들이마시며 팔을 천천히 시작 자세로 내립니다.', '한쪽 팔의 반복을 마친 뒤 오른팔로 수행합니다.'],
    'front dumbbell raise': ['덤벨 한 쌍을 들고 몸통을 곧게 세운 채 덤벨을 허벅지 앞에 둡니다.', '몸통을 흔들지 말고 왼쪽 덤벨을 앞쪽으로 들어 올리며 팔꿈치는 살짝 굽힙니다.', '왼쪽 덤벨을 천천히 내리면서 동시에 오른쪽 덤벨을 들어 올립니다.', '양팔이 각각 권장 반복 횟수를 마칠 때까지 번갈아 반복합니다.'],
    'full range-of-motion lat pulldown': ['서거나 높은 벤치에 앉아 높은 풀리에 연결된 두 손잡이를 반대쪽 손으로 잡아 팔이 교차되게 합니다.', '가슴을 들고 허리의 자연스러운 아치를 유지한 채 일반 랫풀다운처럼 손잡이를 아래로 당깁니다. 하단에서는 손바닥이 서로 마주 보도록 손을 회전한 뒤 천천히 시작 자세로 돌아옵니다.'],
    'hamstring-smr': ['앉은 자세에서 다리를 폼롤러 위에 올려 롤러가 허벅지 뒤쪽에 오게 합니다. 손은 몸 옆이나 뒤에 두어 체중을 지지합니다.', '손으로 엉덩이를 바닥에서 들어 올리고 체중을 한쪽 다리의 폼롤러 위로 옮긴 뒤 해당 다리의 햄스트링을 이완합니다.', '엉덩이 아래부터 무릎 뒤 위쪽까지 폼롤러를 굴리고 긴장 지점에서 10-30초 멈춥니다. 반대쪽도 반복합니다.'],
    'incline inner biceps curl': ['양손에 덤벨을 들고 인클라인 벤치에 눕습니다.', '덤벨은 팔을 편 채 몸 옆에 늘어뜨리고 손바닥은 바깥쪽을 향하게 합니다.', '숨을 내쉬며 덤벨을 바깥쪽과 위쪽으로 컬하고 전완이 측면 삼각근 방향과 일치하게 유지합니다.', '상단에서 1초간 수축한 뒤 숨을 들이마시며 같은 경로로 천천히 내립니다.', '권장 반복 횟수만큼 반복합니다.'],
    'knee/hip raise on parallel bars': ['수직 레그 레이즈 벤치에 몸을 고정하고 전완을 패드에 올린 뒤 손잡이를 잡습니다.', '몸통은 곧게 세우고 허리는 패드에 붙이며 다리는 바닥을 향해 뻗습니다.', '숨을 내쉬며 다리를 편 상태로 들어 올려 바닥과 거의 평행해질 때까지 올리고 1초간 멈춥니다.', '숨을 들이마시며 천천히 시작 자세로 돌아갑니다.', '권장 반복 횟수만큼 반복합니다.'],
    'kneeling cable crunch with alternating oblique twists': ['높은 풀리 케이블에 로프를 연결하고 앞쪽 바닥에 매트를 둡니다.', '양손으로 로프를 잡고 타워에서 약 두 발짝 뒤에 무릎을 꿇습니다.', '손이 귀 옆에 오도록 로프를 머리 뒤에 둡니다.', '손 위치를 유지한 채 복근을 수축하여 팔꿈치가 무릎에 닿을 때까지 아래로 크런치합니다.', '하단에서 잠시 멈춘 뒤 천천히 통제하며 시작 자세로 올라옵니다.', '같은 하강 동작을 반복하다가 중간 지점에서 한쪽 팔꿈치를 반대쪽 무릎으로 회전합니다.', '다시 하단에서 잠시 멈춘 뒤 통제하며 시작 자세로 올라옵니다.', '이번에는 반대쪽 팔꿈치를 반대쪽 무릎으로 회전합니다.', '이 동작을 실패 지점까지 이어갑니다.'],
    'kneeling forearm stretch': ['매트 위에 무릎을 꿇고 손바닥을 바닥에 붙인 뒤 손가락이 무릎 쪽을 향하게 합니다.', '손바닥을 바닥에 붙인 채 천천히 몸을 뒤로 이동해 손목과 전완에 스트레칭이 느껴질 때 20-30초 유지합니다.'],
    'kneeling high pulley row': ['머리 위에 있는 풀리에서 적절한 중량을 선택하고 로프를 연결한 뒤, 몇 발짝 떨어져 무릎을 꿇고 두 팔을 펴서 로프를 잡습니다.', '팔꿈치를 굽히고 어깨를 충분히 뒤로 당기며 로프를 윗가슴 쪽으로 당깁니다.', '잠시 멈춘 뒤 천천히 시작 자세로 돌아옵니다.'],
    'kneeling single-arm high pulley row': ['높은 풀리에 단일 손잡이를 연결하고 중량을 선택합니다.', '케이블 타워 앞에 무릎을 꿇고 한 손으로 케이블을 잡아 팔을 폅니다.', '손바닥이 앞을 향한 상태에서 시작해 팔꿈치를 굽히고 견갑골을 뒤로 당기며 중량을 몸통 쪽으로 당깁니다. 완료 지점에서는 손바닥이 자신을 향하도록 손목을 회전합니다.', '잠시 멈춘 뒤 시작 자세로 돌아옵니다.'],
    'leverage shoulder press': ['핀에 적절한 중량을 싣고 좌석을 키에 맞게 조절합니다. 손잡이는 시작 시 어깨 위쪽 근처에 있어야 합니다.', '팔꿈치를 펴며 손잡이를 위로 밀어 올립니다.', '상단에서 잠시 멈춘 뒤 중량을 시작 지점 바로 위까지 내리고, 세트가 끝날 때까지 근육 긴장을 유지합니다.'],
    'looking at ceiling': ['바닥에 무릎을 꿇고 양손으로 발뒤꿈치를 잡습니다.', '엉덩이를 위와 앞으로 들어 올리며 머리를 뒤로 젖혀 천장을 바라보고 등 아치를 만듭니다.'],
    'machine shoulder (military) press': ['숄더 프레스 머신에 앉아 중량을 선택합니다.', '팔꿈치를 굽히고 몸통과 같은 선에 두며 양옆 손잡이를 잡습니다.', '숨을 내쉬며 손잡이를 들어 올려 팔을 완전히 펴고 상단에서 1초간 수축을 유지합니다.', '숨을 들이마시며 손잡이를 천천히 시작 자세로 내립니다.', '권장 반복 횟수만큼 반복합니다.'],
    'monster walk': ['양쪽 발목과 무릎에 밴드를 감습니다. 발을 어깨너비로 벌렸을 때 충분한 장력이 있어야 합니다.', '왼발과 오른발을 번갈아 짧게 앞으로 내디디며 시작합니다.', '몇 걸음 이동한 뒤 반대로 뒤로 걸어 시작 위치로 돌아갑니다.'],
    'one arm lat pulldown': ['적절한 중량을 선택하고 무릎 패드를 조절해 몸이 들리지 않게 합니다. 손잡이를 오버핸드 그립으로 잡습니다.', '팔꿈치를 굽히며 손잡이를 아래로 당기고 팔꿈치를 몸 옆으로 조입니다.', '하단에서 잠시 멈춘 뒤 손잡이를 천천히 시작 자세로 되돌립니다.', '여러 번 반복할 때는 중량이 완전히 돌아가지 않게 하여 근육 긴장을 유지합니다.'],
    'one leg barbell squat': ['평평한 벤치 앞 2-3피트 정도에 등을 벤치로 향하게 서고, 바벨은 몸 앞 바닥에 둡니다.', '무릎을 굽히고 어깨너비보다 넓은 오버핸드 그립으로 바벨을 들어 가슴 위에 올립니다.', '바벨을 머리 위로 들어 올려 목 뒤쪽에 올리고 한쪽 발을 뒤로 보내 발끝을 벤치에 얹습니다. 다른 발은 앞쪽에서 고정합니다.', '숨을 들이마시며 천천히 내려가 허벅지가 바닥과 평행해질 때까지 낮춥니다.', '가슴과 엉덩이를 이끌며 대퇴사두근을 수축해 숨을 내쉬며 시작 자세로 올라옵니다.', '권장 반복 횟수만큼 반복합니다.', '다리를 바꾸어 반복합니다.'],
    'one-arm side laterals': ['덤벨을 한 손에 들고, 반대 손은 안정적인 물체를 잡아 균형을 유지합니다.', '몸통을 곧게 세우고 덤벨을 몸 옆에 늘어뜨립니다.', '몸통을 흔들지 않고 팔꿈치를 살짝 굽힌 채 덤벨을 옆으로 들어 올려 팔이 바닥과 평행해질 때까지 올립니다.', '숨을 들이마시며 덤벨을 천천히 시작 자세로 내립니다.', '권장 반복 횟수만큼 반복합니다.', '팔을 바꿔 반복합니다.'],
    'physioball hip bridge': ['상부 등이 볼 위에 오도록 누워 엉덩이는 지지되지 않게 하고 양발은 바닥에 둡니다.', '둔근과 햄스트링을 사용해 고관절을 펴며 엉덩이를 위로 들어 브리지 자세를 만듭니다.', '상단에서 잠시 멈춘 뒤 시작 자세로 돌아옵니다.'],
    'rear leg raises': ['운동 매트 위에서 양손과 무릎을 대고 엎드립니다. 머리는 앞을 향하고 무릎은 약 90도로 굽힙니다.', '한쪽 다리를 위와 뒤로 뻗어 무릎과 고관절을 함께 폅니다. 5-10회 반복한 뒤 반대쪽으로 바꿉니다.'],
    'rope straight-arm pulldown': ['높은 풀리에 로프를 연결하고 중량을 선택합니다. 풀리에서 몇 걸음 뒤에 서고 양손으로 로프를 잡습니다.', '팔을 곧게 유지한 채 어깨를 펴며 로프를 허벅지까지 아래로 당깁니다.', '하단에서 잠시 멈추고 광배근을 조입니다.', '중량이 완전히 내려앉지 않게 하며 시작 자세로 돌아옵니다.'],
    'seated cable shoulder press': ['적절한 중량으로 조절하고 앉아 손잡이를 잡습니다. 상완은 몸과 약 90도를 이루고 머리와 가슴은 들어 올립니다.', '팔꿈치를 펴며 손잡이를 머리 위에서 서로 가까워지도록 밀어 올립니다.', '상단에서 잠시 멈춘 뒤 손잡이를 시작 자세로 되돌리고 케이블 긴장을 유지합니다.', '등을 패드에서 떼고 양손을 번갈아 수행할 수도 있습니다.'],
    'seated dumbbell inner biceps curl': ['평평한 벤치 끝에 앉아 양손에 덤벨을 들고 팔을 늘어뜨립니다. 팔꿈치는 몸통에 가깝게 둡니다.', '손바닥이 안쪽을 향하도록 중립 위치로 돌립니다.', '상완을 고정한 채 덤벨을 바깥쪽과 위쪽으로 컬하고, 들어 올리며 손바닥을 바깥쪽으로 돌립니다.', '전완만 움직이고 이두근이 완전히 수축될 때까지 올린 뒤 상단에서 1초간 조입니다.', '숨을 들이마시며 덤벨을 천천히 시작 자세로 내리고 다시 중립 그립으로 돌립니다.', '권장 반복 횟수만큼 반복합니다.'],
    'seated good mornings': ['파워랙 안에 박스를 설치하고 안전핀을 적절한 높이에 맞춥니다. 바 아래로 들어가 바를 승모근 위가 아닌 어깨 뒤쪽에 둡니다.', '바를 랙에서 빼고 허리 아치를 단단히 만든 뒤 머리는 앞을 향하게 합니다. 등, 어깨, 코어를 조인 상태로 엉덩이를 뒤로 보내 박스에 앉습니다.', '바를 단단히 고정한 채 고관절에서 최대한 앞으로 접습니다.', '핀 바로 위에서 잠시 멈춘 뒤 몸통이 다시 곧게 설 때까지 반대로 움직입니다.'],
    'single leg glute bridge': ['바닥에 누워 발을 평평하게 두고 무릎을 굽힙니다.', '한쪽 다리를 바닥에서 들어 올리고 무릎을 가슴 쪽으로 당깁니다.', '발뒤꿈치로 바닥을 밀며 고관절을 펴고 둔근을 바닥에서 들어 올립니다.', '가능한 만큼 펴고 잠시 멈춘 뒤 시작 자세로 돌아옵니다.'],
    'single-leg high box squat': ['랙 안에 박스를 놓고 박스 위쪽에 밴드나 로프를 고정합니다.', '박스 앞에 서서 한쪽 발로 박스에 올라 완전히 선 자세가 되고, 다른 다리는 지지하지 않은 채 둡니다. 균형을 위해 밴드를 잡습니다.', '같은 다리로 계속 올라갔다 내려온 뒤 반대쪽으로 바꿉니다.'],
    'smith machine overhead shoulder press': ['스미스 머신 아래에 평평한 벤치 또는 등받이 있는 벤치를 놓고, 앉았을 때 팔을 거의 펴서 바에 닿을 수 있는 높이에 바벨을 맞춥니다.', '올바른 높이가 되면 바벨보다 약간 뒤에 앉고 발을 고정합니다. 손바닥이 앞을 향하게 바를 잡고 잠금을 풀어 팔이 완전히 펴질 때까지 들어 올립니다.', '숨을 들이마시며 바벨이 턱 높이에 올 때까지 천천히 내립니다.', '숨을 내쉬며 어깨를 사용해 바벨을 시작 자세로 밀어 올립니다.', '권장 반복 횟수만큼 반복합니다.'],
    'smith machine stiff-legged deadlift': ['스미스 머신의 바를 허벅지 중간 높이로 설정합니다. 바에 중량을 싣고 어깨너비 오버핸드 그립으로 잡습니다.', '등을 곧게 유지한 채 팔을 완전히 펴며 바를 들어 올립니다. 몸통을 세우고 발은 어깨너비 또는 더 좁게 둡니다. 무릎은 살짝 굽힙니다.', '무릎을 고정하고 등을 곧게 유지한 채 허리에서 접어 바벨을 발등 위쪽으로 내립니다. 햄스트링에 늘어나는 느낌이 들 때까지 내려갑니다.', '햄스트링이 늘어나는 느낌이 들면 고관절과 허리를 펴며 몸통을 다시 세워 시작 자세로 돌아옵니다.', '권장 반복 횟수만큼 반복합니다.'],
    'smith single-leg split squat': ['스미스 머신 뒤쪽 2-3피트 지점에 평평한 벤치를 놓고 바를 키에 맞는 높이로 설정합니다. 바 아래로 들어가 어깨 뒤쪽에 바를 올립니다.', '양손으로 바를 잡고 잠금을 푼 뒤 다리로 밀며 몸통을 세워 바를 랙에서 들어 올립니다.', '한쪽 발을 바 아래 약간 앞쪽에 두고 다른 다리는 뒤로 뻗어 발등을 벤치에 올립니다.', '머리를 들고 곧은 자세를 유지하며 무릎을 굽혀 천천히 내려갑니다. 앞다리 각도가 90도보다 약간 작아질 때까지 내려갑니다.', '숨을 내쉬며 주로 앞발 뒤꿈치로 바닥을 밀어 다리를 펴고 시작 자세로 돌아옵니다.', '권장 반복 횟수만큼 반복합니다.', '다리를 바꾸어 반복합니다.'],
    'stiff leg barbell good morning': ['안전을 위해 이 운동은 스쿼트 랙 안에서 수행하는 것이 좋습니다. 바를 키에 맞는 높이로 설정하고 바 아래로 들어가 어깨 뒤쪽에 올립니다.', '양손으로 바를 잡고 다리로 밀며 몸통을 세워 바를 랙에서 들어 올립니다.', '랙에서 물러나 발을 어깨너비로 두고 머리는 들며 등을 곧게 유지합니다.', '다리를 고정한 채 숨을 들이마시며 고관절에서 접어 몸통을 앞으로 숙이고, 몸통이 바닥과 평행해질 때까지 내립니다.', '숨을 내쉬며 몸통을 들어 올려 시작 자세로 돌아옵니다.', '권장 반복 횟수만큼 반복합니다.'],
    'straight-arm pulldown': ['랫풀다운 머신 상단 풀리의 넓은 바를 어깨너비보다 넓은 오버핸드 그립으로 잡고 약 두 걸음 뒤로 물러납니다.', '허리에서 몸통을 약 30도 앞으로 숙이고 팔을 앞쪽으로 완전히 편 상태로 유지하되 팔꿈치는 살짝 굽힙니다.', '팔을 곧게 유지하며 광배근을 수축해 손이 허벅지 옆에 올 때까지 바를 아래로 당깁니다.', '팔을 곧게 유지한 채 숨을 들이마시며 시작 자세로 돌아옵니다.', '권장 반복 횟수만큼 반복합니다.'],
    'wide-grip lat pulldown': ['상단 풀리에 넓은 바가 달린 풀다운 머신에 앉고 무릎 패드를 키에 맞게 조절합니다.', '넓은 오버핸드 그립으로 바를 잡습니다.', '팔을 앞으로 펴서 바를 잡은 상태에서 몸통을 약 30도 뒤로 기울이고 허리의 자연스러운 곡선을 만들며 가슴을 내밉니다.', '숨을 내쉬며 어깨와 상완을 아래와 뒤로 당겨 바가 윗가슴에 닿을 때까지 내립니다.', '수축 지점에서 어깨뼈를 모아 1초간 멈춘 뒤 팔이 완전히 펴지고 광배근이 늘어날 때까지 바를 천천히 올립니다.', '정해진 반복 횟수만큼 반복합니다.'],
    'wrist circles': ['발을 어깨너비로 벌리고 똑바로 서서 팔을 양옆으로 들어 올려 바닥과 평행하게 완전히 폅니다.', '손목을 제외한 몸 전체는 고정하고 양쪽 손목을 앞으로 원을 그리듯 회전합니다.', '권장 반복 횟수만큼 반복합니다.'],
    'wrist rotations with straight bar': ['양손으로 바벨을 잡고 손바닥은 아래를 향하게 하며 손 간격은 어깨너비 정도로 둡니다.', '양손을 번갈아 손목을 펴며 신문지를 말듯이 바를 돌립니다. 실패 지점까지 앞뒤로 번갈아 수행합니다.', '손목을 굽혀 반대 방향으로 돌립니다. 실패 지점까지 번갈아 계속합니다.'],
  },
}

const UI_TEXT_OLD = String.raw`
  zh: {
    search: '鎼滅储',
    searchPlaceholder: '鍔ㄤ綔鍚嶇О / 鑲岀兢 / 瑕佺偣',
    connecting: '杩炴帴涓?,
    apiOnline: 'API 鍦ㄧ嚎',
    apiOffline: 'API 绂荤嚎',
    unknown: '鏈煡',
    backToLibrary: '杩斿洖鍔ㄤ綔搴?,
    addWrongBook: '鍔犲叆鏄撻敊鏈?,
    removeWrongBook: '绉诲嚭鏄撻敊鏈?,
    steps: '鍔ㄤ綔姝ラ',
    keyPoints: '鏍稿績瑕佺偣',
    all: '鍏ㄩ儴',
    allExercises: '鍏ㄩ儴鍔ㄤ綔',
    wrongBook: '鏄撻敊鏈?,
    targetMuscles: '鐩爣鑲岀兢',
    exerciseLibrary: 'Exercise Library',
    muscleMap: 'Muscle Map',
    target: 'Target',
    frontView: 'Front',
    backView: 'Back',
    front: '姝ｉ潰',
    back: '鑳岄潰',
    exerciseCount: '{count} 涓姩浣?,
    searchingFor: '鎼滅储锛歿keyword}',
    details: '璇︽儏',
    noBackend: '鍚庣杩樻病鏈夎繛鎺?,
    emptyWrongBook: '鏄撻敊鏈负绌?,
    noMatches: '鏆傛棤鍖归厤鍔ㄤ綔',
    backendHint: '鍚姩 Django 鏈嶅姟鍚庯紝鍔ㄤ綔搴撲細鑷姩鍔犺浇銆?,
    searchHint: '鎹竴涓叧閿瘝锛屾垨鑰呭垏鎹㈠埌鍏朵粬缁嗗垎鑲岀兢銆?,
    emptyFilterHint: '杩欎釜缁嗗垎鑲岀兢杩樻病鏈夊綍鍏ュ姩浣溿€?,
    wrongBookPlaceholder: '璁板綍瀹规槗鍋氶敊鐨勫湴鏂?,
    alreadyInWrongBook: '杩欎釜鍔ㄤ綔宸茬粡鍔犲叆鏄撻敊鏈€?,
    noMuscleAction: '杩欎釜鍖哄煙鏆傛椂娌℃湁瀵瑰簲鍔ㄤ綔',
    noExerciseText: '鏆傛棤鍔ㄤ綔璇存槑',
    action: '鍔ㄤ綔',
    addedWrongBook: '宸插姞鍏ユ槗閿欐湰',
    removedWrongBook: '宸茬Щ鍑烘槗閿欐湰',
    actionFailed: '鎿嶄綔澶辫触',
    backendFailed: '鍚庣杩炴帴澶辫触',
    navLibrary: '鍔ㄤ綔搴?,
    navPlans: '璁粌璁″垝',
    navLogs: '璁粌鏃ュ織',
    navTools: '宸ュ叿',
    tool_calories_label: '鍗¤矾閲岃绠楀櫒',
    tool_calories_title: '鍗¤矾閲岃绠楀櫒',
    tool_calories_subtitle: '鏍规嵁鍩虹浠ｈ阿銆佹椿鍔ㄦ按骞冲拰鐩爣浼扮畻姣忔棩鐑噺銆?,
    tool_macros_label: '瀹忛噺钀ュ吇绱?,
    tool_macros_title: '瀹忛噺钀ュ吇绱犺绠楀櫒',
    tool_macros_subtitle: '鎸夐ギ椋熺瓥鐣ユ媶鍒嗙⒊姘淬€佽泲鐧借川鍜岃剛鑲€?,
    'tool_one-rm_label': '1RM',
    'tool_one-rm_title': '1RM 璁＄畻鍣?,
    'tool_one-rm_subtitle': '杈撳叆閲嶉噺鍜屾鏁帮紝浼扮畻鏈€澶у崟娆″姏閲忋€?,
    planHeroKicker: 'Workout Planner',
    planHeroTitle: '璁粌璁″垝鐢熸垚鍣?,
    planHeroSubtitle: '鏍规嵁鐩爣鍜屾瘡鍛ㄨ缁冮鐜囷紝鑷姩浠庡姩浣滃簱缁勫悎涓€鍛ㄨ鍒掞紝骞惰褰曚粖鏃ュ畬鎴愯繘搴︺€?,
    todayWorkout: '浠婃棩璁粌',
    recoveryStretch: '鎭㈠ / 鎷変几',
    exerciseUnit: '{count} 涓姩浣?,
    planGoal: '璁粌鐩爣',
    weeklyFrequency: '姣忓懆棰戠巼',
    resetCompletion: '閲嶇疆瀹屾垚璁板綍',
    planType: '璁″垝绫诲瀷',
    trainingDays: '璁粌鏃?,
    daysPerWeek: '{count} 澶?/ 鍛?,
    activeRecoveryOtherDays: '鍏朵綑鏃堕棿瀹夋帓涓诲姩鎭㈠',
    weeklyExerciseCount: '鍛ㄥ姩浣滄暟',
    matchedFromLibrary: '鏉ヨ嚜褰撳墠鍔ㄤ綔搴撳尮閰?,
    completionProgress: '瀹屾垚杩涘害',
    savedLocally: '鏈湴娴忚鍣ㄤ繚瀛?,
    rest: '浼戞伅',
    completed: '瀹屾垚',
    activeRecoveryTipsTitle: '涓诲姩鎭㈠寤鸿',
    activeRecoveryTips: '杩涜 20-30 鍒嗛挓杞绘澗姝ヨ銆佹场娌酱鏀炬澗鎴栨媺浼革紝淇濊瘉鐫＄湢鍜岃ˉ姘达紝涓轰笅涓€娆¤缁冩仮澶嶄綋鑳姐€?,
    setsByReps: '{sets} 缁?脳 {reps}',
    viewExercise: '鏌ョ湅鍔ㄤ綔',
    planEmptyTitle: '褰撳墠鍔ㄤ綔搴撹繕娌℃湁鍖归厤鍔ㄤ綔',
    planEmptyMessage: '璇峰厛鍚姩鍚庣骞跺姞杞藉姩浣滃簱锛屾垨鍒囨崲鍏朵粬鐩爣/棰戠巼銆?,
    basicInfo: '鍩虹淇℃伅',
    male: '鐢锋€?,
    female: '濂虫€?,
    age: '骞撮緞',
    height: '韬珮',
    weight: '浣撻噸',
    activityLevel: '娲诲姩姘村钩',
    activitySedentary: '涔呭潗锛堝緢灏?鏃犺繍鍔級',
    activityLight: '杞诲害娲诲姩锛堟瘡鍛?1-3 澶╋級',
    activityModerate: '涓害娲诲姩锛堟瘡鍛?3-5 澶╋級',
    activityHigh: '楂樺己搴︽椿鍔紙姣忓懆 6-7 澶╋級',
    activityAthlete: '杩愬姩鍛樼骇鍒?,
    goal: '鐩爣',
    goalFatLoss: '鍑忚剛',
    goalMaintain: '淇濇寔浣撻噸',
    goalLeanGain: '缂撴參澧炶倢',
    goalFastGain: '蹇€熷閲?,
    dailyCaloriesSuggestion: '姣忔棩鐑噺寤鸿',
    goalAdjustment: '鐩爣璋冩暣',
    macroDistribution: '瀹忛噺钀ュ吇绱犲垎甯?,
    dailyCalories: '姣忔棩鍗¤矾閲?,
    mealsPerDay: '姣忔棩鐢ㄩ娆℃暟',
    perDayUnit: '/澶?,
    macroBreakdown: '瀹忛噺钀ュ吇绱犲垎瑙?,
    carbs: '纰虫按鍖栧悎鐗?,
    protein: '铔嬬櫧璐?,
    fat: '鑴傝偑',
    perMeal: '姣忛',
    liftingPerformance: '涓鹃噸琛ㄧ幇',
    repsCompleted: '瀹屾垚娆℃暟',
    repsUnit: '娆?,
    liftedWeight: '涓捐捣閲嶉噺',
    estimatedOneRm: '鎮ㄧ殑浼扮畻 1RM',
    planGoal_beginner: '鏂版墜鍏ラ棬',
    planGoal_beginner_description: '鍏ㄨ韩璁粌锛屽缓绔嬪姩浣滄ā寮?,
    planGoal_hypertrophy: '澧炶倢濉戝舰',
    planGoal_hypertrophy_description: '鍒嗗寲璁粌锛屽鍔犺缁冨閲?,
    planGoal_fatloss: '鍑忚剛浣撹兘',
    planGoal_fatloss_description: '鍏ㄨ韩寰幆锛屾彁楂樻秷鑰?,
    planGoal_strength: '鍔涢噺鎻愬崌',
    planGoal_strength_description: '澶嶅悎鍔ㄤ綔浼樺厛锛岃緝浣庢鏁?,
    frequencyOption: '姣忓懆 {count} 澶?,
    monday: '鍛ㄤ竴',
    Tuesday: '鍛ㄤ簩',
    tuesday: '鍛ㄤ簩',
    wednesday: '鍛ㄤ笁',
    thursday: '鍛ㄥ洓',
    friday: '鍛ㄤ簲',
    saturday: '鍛ㄥ叚',
    sunday: '鍛ㄦ棩',
    restActive: '浼戞伅 / 涓诲姩鎭㈠',
    restDayNote: '鎭㈠涔熸槸璁″垝鐨勪竴閮ㄥ垎銆備繚鎸佽交搴︽椿鍔ㄥ拰鍏呰冻鐫＄湢銆?,
    training: '璁粌',
    planNote_beginner: '鍔ㄤ綔淇濇寔鏍囧噯锛岀粍闂翠紤鎭?60-90 绉掞紝鍏堟帉鎻¤妭濂忓啀澧炲姞閲嶉噺銆?,
    planNote_hypertrophy: '姣忕粍淇濈暀 1-2 娆′綑鍔涳紝缁勯棿浼戞伅 60-90 绉掞紝鍏虫敞娉垫劅鍜屾帶鍒躲€?,
    planNote_fatloss: '鍔ㄤ綔涔嬮棿缂╃煭浼戞伅锛岀粍闂?30-60 绉掞紝淇濇寔蹇冪巼浣嗕笉瑕佺壓鐗插姩浣滆川閲忋€?,
    planNote_strength: '浣跨敤鍙帶鐨勫ぇ閲嶉噺锛岀粍闂翠紤鎭?2-3 鍒嗛挓锛屼紭鍏堜繚璇佸姩浣滅ǔ瀹氥€?,
    repsRange: '{range} 娆?,
    restSeconds: '浼戞伅 {range} 绉?,
    restMinutes: '浼戞伅 {range} 鍒嗛挓',
    macroPlan_balanced: '鍧囪　',
    'macroPlan_low-fat': '浣庤剛',
    'macroPlan_low-carb': '浣庣⒊',
    'macroPlan_high-protein': '楂樿泲鐧?,
    logHeroKicker: 'Training Log',
    logHeroTitle: '璁粌鏃ュ織 / 杩涘害涓績',
    logHeroSubtitle: '鑷姩璁板綍璁″垝瀹屾垚鎯呭喌锛岀敤鏃ュ巻鏌ョ湅鎵撳崱锛屽苟杩借釜鏈€杩戣缁冭秼鍔裤€?,
    thisMonth: '鏈湀',
    workoutDays: '璁粌鏃?,
    streak: '杩炵画鎵撳崱',
    days: '澶?,
    monthLabel: '{year} 骞?{month} 鏈?,
    noTrainingToday: '杩欎竴澶╄繕娌℃湁璁粌璁板綍',
    emptyLogDayTitle: '鏆傛棤璁粌鏃ュ織',
    emptyLogDayMessage: '鍦ㄨ缁冭鍒掗噷鍕鹃€夊畬鎴愬姩浣滃悗锛岃繖閲屼細鑷姩鐢熸垚褰撳ぉ璁板綍銆?,
    progressTrend: '杩涙瓒嬪娍',
    lastFourWeeks: '鏈€杩?4 鍛ㄥ畬鎴愬姩浣滆秼鍔?,
    completedTotal: '瀹屾垚鎬绘暟',
    trainingLogSyncFailed: '璁粌鏃ュ織鍚屾澶辫触',
  },
  en: {
    search: 'Search',
    searchPlaceholder: 'Exercise / muscle / cue',
    connecting: 'Connecting',
    apiOnline: 'API online',
    apiOffline: 'API offline',
    unknown: 'Unknown',
    backToLibrary: 'Back to library',
    addWrongBook: 'Add to mistake book',
    removeWrongBook: 'Remove from mistake book',
    steps: 'Instructions',
    keyPoints: 'Key points',
    all: 'All',
    allExercises: 'All exercises',
    wrongBook: 'Mistake book',
    targetMuscles: 'Target muscles',
    exerciseLibrary: 'Exercise Library',
    muscleMap: 'Muscle Map',
    target: 'Target',
    frontView: 'Front',
    backView: 'Back',
    front: 'Front',
    back: 'Back',
    exerciseCount: '{count} exercises',
    searchingFor: 'Searching: {keyword}',
    details: 'Details',
    noBackend: 'Backend is not connected',
    emptyWrongBook: 'Mistake book is empty',
    noMatches: 'No matching exercises',
    backendHint: 'Start the Django service and exercises will load automatically.',
    searchHint: 'Try another keyword or switch to another muscle group.',
    emptyFilterHint: 'No exercises have been added for this muscle group yet.',
    wrongBookPlaceholder: 'Note common mistakes',
    alreadyInWrongBook: 'This exercise is already in the mistake book.',
    wrongReason: 'Error reason',
    masteryStatus: 'Mastery status',
    saveWrongBook: 'Save mistake info',
    wrongBookSaved: 'Mistake info saved',
    wrongReviewTitle: 'Mistake review',
    fixedThisTime: 'No mistake this time',
    stillWrong: 'Still made a mistake',
    reviewFixedSaved: 'Correction recorded',
    reviewWrongSaved: 'Mistake recorded',
    errorCount: 'Mistakes',
    successStreak: 'Correct streak',
    wrongReason_form: 'Unstable form',
    wrongReason_muscle: 'Poor muscle activation',
    wrongReason_joint: 'Joint discomfort',
    wrongReason_weight: 'Too much weight',
    wrongReason_path: 'Wrong movement path',
    wrongReason_breathing: 'Breathing rhythm error',
    mastery_unfixed: 'Not mastered',
    mastery_practicing: 'Practicing',
    mastery_mastered: 'Mastered',
    noMuscleAction: 'No exercise is linked to this area yet',
    noExerciseText: 'No instructions yet',
    action: 'Exercise',
    addedWrongBook: 'Added to mistake book',
    removedWrongBook: 'Removed from mistake book',
    actionFailed: 'Action failed',
    backendFailed: 'Backend connection failed',
    navLibrary: 'Exercise Library',
    navPlans: 'Training Plans',
    navLogs: 'Training Log',
    navTools: 'Tools',
    tool_calories_label: 'Calorie Calculator',
    tool_calories_title: 'Calorie Calculator',
    tool_calories_subtitle: 'Estimate daily calories from BMR, activity level, and goal.',
    tool_macros_label: 'Macros',
    tool_macros_title: 'Macro Calculator',
    tool_macros_subtitle: 'Split carbs, protein, and fat by nutrition strategy.',
    'tool_one-rm_label': '1RM',
    'tool_one-rm_title': '1RM Calculator',
    'tool_one-rm_subtitle': 'Enter weight and reps to estimate your one-rep max.',
    planHeroKicker: 'Workout Planner',
    planHeroTitle: 'Training Plan Generator',
    planHeroSubtitle: 'Build a weekly plan from the exercise library based on your goal and weekly frequency, then track today鈥檚 progress.',
    todayWorkout: 'Today鈥檚 workout',
    recoveryStretch: 'Recovery / Mobility',
    exerciseUnit: '{count} exercises',
    planGoal: 'Training goal',
    weeklyFrequency: 'Weekly frequency',
    resetCompletion: 'Reset completion records',
    planType: 'Plan type',
    trainingDays: 'Training days',
    daysPerWeek: '{count} days / week',
    activeRecoveryOtherDays: 'Use the remaining days for active recovery',
    weeklyExerciseCount: 'Weekly exercises',
    matchedFromLibrary: 'Matched from the current library',
    completionProgress: 'Completion progress',
    savedLocally: 'Saved in this browser',
    rest: 'Rest',
    completed: 'Completed',
    activeRecoveryTipsTitle: 'Active recovery tips',
    activeRecoveryTips: 'Do 20-30 minutes of easy walking, foam rolling, or stretching. Prioritize sleep and hydration to recover for the next session.',
    setsByReps: '{sets} sets 脳 {reps}',
    viewExercise: 'View exercise',
    planEmptyTitle: 'No matching exercises in the current library',
    planEmptyMessage: 'Start the backend and load the exercise library, or switch to another goal/frequency.',
    basicInfo: 'Basic information',
    male: 'Male',
    female: 'Female',
    age: 'Age',
    height: 'Height',
    weight: 'Weight',
    activityLevel: 'Activity level',
    activitySedentary: 'Sedentary (little or no exercise)',
    activityLight: 'Lightly active (1-3 days/week)',
    activityModerate: 'Moderately active (3-5 days/week)',
    activityHigh: 'Very active (6-7 days/week)',
    activityAthlete: 'Athlete level',
    goal: 'Goal',
    goalFatLoss: 'Fat loss',
    goalMaintain: 'Maintain weight',
    goalLeanGain: 'Lean muscle gain',
    goalFastGain: 'Fast weight gain',
    dailyCaloriesSuggestion: 'Daily calorie target',
    goalAdjustment: 'Goal adjustment',
    macroDistribution: 'Macro distribution',
    dailyCalories: 'Daily calories',
    mealsPerDay: 'Meals per day',
    perDayUnit: '/day',
    macroBreakdown: 'Macro breakdown',
    carbs: 'Carbs',
    protein: 'Protein',
    fat: 'Fat',
    perMeal: 'per meal',
    liftingPerformance: 'Lifting performance',
    repsCompleted: 'Reps completed',
    repsUnit: 'reps',
    liftedWeight: 'Weight lifted',
    estimatedOneRm: 'Your estimated 1RM',
    planGoal_beginner: 'Beginner',
    planGoal_beginner_description: 'Full-body training to build movement patterns',
    planGoal_hypertrophy: 'Hypertrophy',
    planGoal_hypertrophy_description: 'Split training with higher weekly volume',
    planGoal_fatloss: 'Fat loss conditioning',
    planGoal_fatloss_description: 'Full-body circuits to increase expenditure',
    planGoal_strength: 'Strength',
    planGoal_strength_description: 'Compound lifts first with lower reps',
    frequencyOption: '{count} days per week',
    monday: 'Mon',
    tuesday: 'Tue',
    wednesday: 'Wed',
    thursday: 'Thu',
    friday: 'Fri',
    saturday: 'Sat',
    sunday: 'Sun',
    restActive: 'Rest / Active recovery',
    restDayNote: 'Recovery is part of the plan. Keep light movement and enough sleep.',
    training: 'Training',
    planNote_beginner: 'Keep technique clean, rest 60-90 seconds, and master the rhythm before adding load.',
    planNote_hypertrophy: 'Leave 1-2 reps in reserve, rest 60-90 seconds, and focus on control and muscle tension.',
    planNote_fatloss: 'Shorten transitions, rest 30-60 seconds, keep your heart rate up without sacrificing form.',
    planNote_strength: 'Use heavy but controlled loads, rest 2-3 minutes, and prioritize stable technique.',
    repsRange: '{range} reps',
    restSeconds: 'Rest {range} sec',
    restMinutes: 'Rest {range} min',
    macroPlan_balanced: 'Balanced',
    'macroPlan_low-fat': 'Low fat',
    'macroPlan_low-carb': 'Low carb',
    'macroPlan_high-protein': 'High protein',
    logHeroKicker: 'Training Log',
    logHeroTitle: 'Training Log / Progress Center',
    logHeroSubtitle: 'Automatically save completed plan items, review check-ins on a calendar, and track recent training trends.',
    thisMonth: 'This month',
    workoutDays: 'workout days',
    streak: 'Streak',
    days: 'days',
    monthLabel: '{year}-{month}',
    noTrainingToday: 'No training record for this day',
    emptyLogDayTitle: 'No training log yet',
    emptyLogDayMessage: 'Complete exercises in the training plan and this day will be recorded automatically.',
    progressTrend: 'Progress trend',
    lastFourWeeks: 'Completed exercises over the last 4 weeks',
    completedTotal: 'Completed total',
    trainingLogSyncFailed: 'Training log sync failed',
  },
  ko: {
    search: '瓴€靸?,
    searchPlaceholder: '鞖措彊 鞚措 / 攴检湣 / 韽澑韸?,
    connecting: '鞐瓣舶 欷?,
    apiOnline: 'API 鞓澕鞚?,
    apiOffline: 'API 鞓ろ攧霛检澑',
    unknown: '鞎?靾?鞐嗢潓',
    backToLibrary: '鞖措彊 氇╇鞙茧',
    addWrongBook: '鞓る嫷雲疙姼 於旉皜',
    removeWrongBook: '鞓る嫷雲疙姼 鞝滉卑',
    steps: '霃欖瀾 靾滌劀',
    keyPoints: '頃奠嫭 韽澑韸?,
    all: '鞝勳泊',
    allExercises: '鞝勳泊 鞖措彊',
    wrongBook: '鞓る嫷雲疙姼',
    targetMuscles: '氇╉憸 攴检湣',
    exerciseLibrary: '鞖措彊 霛检澊敫岆煬毽?,
    muscleMap: '攴检湣 歆€霃?,
    target: '韮€旯?,
    frontView: '鞎炿┐',
    backView: '霋冯┐',
    front: '鞎炿┐',
    back: '霋冯┐',
    exerciseCount: '{count}臧?鞖措彊',
    searchingFor: '瓴€靸? {keyword}',
    details: '靸侅劯',
    noBackend: '氚膘棓霌滉皜 鞐瓣舶霅橃 鞎婌晿鞀惦媹雼?,
    emptyWrongBook: '鞓る嫷雲疙姼臧€ 牍勳柎 鞛堨姷雼堧嫟',
    noMatches: '鞚检箻頃橂姅 鞖措彊鞚?鞐嗢姷雼堧嫟',
    backendHint: 'Django 靹滊矂毳?鞁滌瀾頃橂┐ 鞖措彊 雿办澊韯瓣皜 鞛愲彊鞙茧 搿滊摐霅╇媹雼?',
    searchHint: '雼るジ 韨れ泴霌滊ゼ 鞛呺牓頃橁卑雮?雼るジ 攴检湣 攴鸽９鞚?靹犿儩頃橃劯鞖?',
    emptyFilterHint: '鞚?靹鸽秬 攴检湣 攴鸽９鞐愲姅 鞎勳 鞖措彊鞚?鞐嗢姷雼堧嫟.',
    wrongBookPlaceholder: '鞛愳＜ 韹€毽姅 攵€攵勳潉 旮半頃橃劯鞖?,
    alreadyInWrongBook: '鞚措 鞓る嫷雲疙姼鞐?於旉皜霅?鞖措彊鞛呺媹雼?',
    noMuscleAction: '鞚?攵€鞙勳棎 鞐瓣舶霅?鞖措彊鞚?鞎勳 鞐嗢姷雼堧嫟',
    noExerciseText: '霃欖瀾 靹る獏鞚?鞐嗢姷雼堧嫟',
    action: '鞖措彊',
    addedWrongBook: '鞓る嫷雲疙姼鞐?於旉皜頄堨姷雼堧嫟',
    removedWrongBook: '鞓る嫷雲疙姼鞐愳劀 鞝滉卑頄堨姷雼堧嫟',
    actionFailed: '鞛戩梾 鞁ろ尐',
    backendFailed: '氚膘棓霌?鞐瓣舶 鞁ろ尐',
    navLibrary: '鞖措彊 霛检澊敫岆煬毽?,
    navPlans: '頉堧牗 瓿勴殟',
    navLogs: '頉堧牗 搿滉犯',
    navTools: '霃勱惮',
    tool_calories_label: '旃茧毽?瓿勳偘旮?,
    tool_calories_title: '旃茧毽?瓿勳偘旮?,
    tool_calories_subtitle: 'BMR, 頇滊彊 靾橃, 氇╉憸毳?氚旐儠鞙茧 頃橂（ 鞐措焿鞚?於旍爼頃╇媹雼?',
    tool_macros_label: '毵ろ伂搿?,
    tool_macros_title: '毵ろ伂搿?瓿勳偘旮?,
    tool_macros_subtitle: '鞁濍嫧 鞝勲灥鞐?霐半澕 韮勳垬頇旊, 雼氨歆? 歆€氚╈潉 雮橂垥雼堧嫟.',
    'tool_one-rm_label': '1RM',
    'tool_one-rm_title': '1RM 瓿勳偘旮?,
    'tool_one-rm_subtitle': '氍搓矊鞕€ 氚橂车 須熿垬毳?鞛呺牓頃?斓滊寑 1須?欷戨焿鞚?於旍爼頃╇媹雼?',
    planHeroKicker: 'Workout Planner',
    planHeroTitle: '頉堧牗 瓿勴殟 靸濎劚旮?,
    planHeroSubtitle: '氇╉憸鞕€ 欤缄皠 牍堧弰鞐?霐半澕 鞖措彊 霛检澊敫岆煬毽棎靹?欤缄皠 瓿勴殟鞚?毵岆摛瓿?鞓る姌鞚?歆勴枆霃勲ゼ 旮半頃╇媹雼?',
    todayWorkout: '鞓る姌鞚?頉堧牗',
    recoveryStretch: '須岆车 / 鞀ろ姼霠堨弓',
    exerciseUnit: '鞖措彊 {count}臧?,
    planGoal: '頉堧牗 氇╉憸',
    weeklyFrequency: '欤缄皠 牍堧弰',
    resetCompletion: '鞕勲 旮半 齑堦赴頇?,
    planType: '瓿勴殟 鞙犿槙',
    trainingDays: '頉堧牗鞚?,
    daysPerWeek: '欤?{count}鞚?,
    activeRecoveryOtherDays: '雮橂ǜ歆€ 雮犾潃 電ル彊 須岆车鞙茧 甑劚',
    weeklyExerciseCount: '欤缄皠 鞖措彊 靾?,
    matchedFromLibrary: '順勳灛 霛检澊敫岆煬毽棎靹?毵れ弓霅?,
    completionProgress: '鞕勲 歆勴枆霃?,
    savedLocally: '鞚?敫岆澕鞖办爛鞐?鞝€鞛?,
    rest: '頊挫嫕',
    completed: '鞕勲',
    activeRecoveryTipsTitle: '電ル彊 須岆车 韺?,
    activeRecoveryTips: '20-30攵?臧€氩检毚 瓯逢赴, 韽茧·霟?霕愲姅 鞀ろ姼霠堨弓鞚?頃橁碃, 於╇秳頃?靾橂┐瓿?靾橂秳 靹法搿?雼れ潓 頉堧牗鞚?欷€牍勴晿靹胳殧.',
    setsByReps: '{sets}靹疙姼 脳 {reps}',
    viewExercise: '鞖措彊 氤搓赴',
    planEmptyTitle: '順勳灛 霛检澊敫岆煬毽棎 毵れ弓霅橂姅 鞖措彊鞚?鞐嗢姷雼堧嫟',
    planEmptyMessage: '氚膘棓霌滊ゼ 鞁ろ枆頃橁碃 鞖措彊 霛检澊敫岆煬毽ゼ 攵堧煬鞓り卑雮?雼るジ 氇╉憸/牍堧弰搿?氤€瓴巾晿靹胳殧.',
    basicInfo: '旮半掣 鞝曤炒',
    male: '雮劚',
    female: '鞐劚',
    age: '雮橃澊',
    height: '韨?,
    weight: '觳挫',
    activityLevel: '頇滊彊 靾橃',
    activitySedentary: '膦岇嫕 靸濏櫆(鞖措彊 瓯办潣 鞐嗢潓)',
    activityLight: '臧€氩检毚 頇滊彊(欤?1-3鞚?',
    activityModerate: '欷戧皠 頇滊彊(欤?3-5鞚?',
    activityHigh: '雴掛潃 頇滊彊(欤?6-7鞚?',
    activityAthlete: '鞖措彊靹犾垬 靾橃',
    goal: '氇╉憸',
    goalFatLoss: '臧愲焿',
    goalMaintain: '觳挫 鞙犾',
    goalLeanGain: '觳滌矞頌?攴检湣 歃濌皜',
    goalFastGain: '牍犽ジ 歃濍焿',
    dailyCaloriesSuggestion: '鞚检澕 鞐措焿 甓岇灔',
    goalAdjustment: '氇╉憸 臁办爼',
    macroDistribution: '毵ろ伂搿?攵勴彫',
    dailyCalories: '鞚检澕 旃茧毽?,
    mealsPerDay: '頃橂（ 鞁濎偓 須熿垬',
    perDayUnit: '/鞚?,
    macroBreakdown: '毵ろ伂搿?攵勳劃',
    carbs: '韮勳垬頇旊',
    protein: '雼氨歆?,
    fat: '歆€氚?,
    perMeal: '鞁濎偓雼?,
    liftingPerformance: '毽攧韺?靾橅枆',
    repsCompleted: '鞕勲 氚橂车',
    repsUnit: '須?,
    liftedWeight: '霌れ柎 鞓Π 氍搓矊',
    estimatedOneRm: '鞓堨儊 1RM',
    planGoal_beginner: '齑堧炒鞛?,
    planGoal_beginner_description: '鞝勳嫚 頉堧牗鞙茧 鞗€歆侅瀯 韺劥 毵岆摛旮?,
    planGoal_hypertrophy: '攴茧箘雽€',
    planGoal_hypertrophy_description: '攵勴暊 頉堧牗鞙茧 欤缄皠 氤茧エ 歃濌皜',
    planGoal_fatloss: '臧愲焿 旎敂靺旊嫕',
    planGoal_fatloss_description: '鞝勳嫚 靹滍偡鞙茧 靻岆箘霟?歃濌皜',
    planGoal_strength: '攴茧牓 頄レ儊',
    planGoal_strength_description: '氤淀暕 霃欖瀾 鞖办劆, 雮潃 氚橂车',
    frequencyOption: '欤?{count}鞚?,
    monday: '鞗?,
    tuesday: '頇?,
    wednesday: '靾?,
    thursday: '氇?,
    friday: '旮?,
    saturday: '韱?,
    sunday: '鞚?,
    restActive: '頊挫嫕 / 電ル彊 須岆车',
    restDayNote: '須岆车霃?瓿勴殟鞚?鞚茧秬鞛呺媹雼? 臧€氩检毚 鞗€歆侅瀯瓿?於╇秳頃?靾橂┐鞚?鞙犾頃橃劯鞖?',
    training: '頉堧牗',
    planNote_beginner: '霃欖瀾鞚?鞝曧檿頌?鞙犾頃橁碃 靹疙姼 靷澊 60-90齑?靿┌, 毽摤鞚?鞚淀瀸 霋?欷戨焿鞚?鞓Μ靹胳殧.',
    planNote_hypertrophy: '臧?靹疙姼鞐愳劀 1-2須?鞐湢毳?雮赴瓿?60-90齑?靿┌, 旎姼搿り臣 鞛愱饭鞐?歆戩頃橃劯鞖?',
    planNote_fatloss: '霃欖瀾 靷澊 頊挫嫕鞚?欷勳澊瓿?靹疙姼 靷澊 30-60齑?靿┌, 鞛愳劯毳?頃挫箻歆€ 鞎婋姅 氩旍渼鞐愳劀 鞁皶鞚?鞙犾頃橃劯鞖?',
    planNote_strength: '韱奠牅 臧€電ロ暅 瓿犾霟夓潉 靷毄頃橁碃 2-3攵?靿┌, 鞎堨爼鞝侅澑 鞛愳劯毳?鞖办劆頃橃劯鞖?',
    repsRange: '{range}須?,
    restSeconds: '{range}齑?頊挫嫕',
    restMinutes: '{range}攵?頊挫嫕',
    macroPlan_balanced: '攴犿槙',
    'macroPlan_low-fat': '鞝€歆€氚?,
    'macroPlan_low-carb': '鞝€韮勳垬',
    'macroPlan_high-protein': '瓿犽嫧氚?,
    logHeroKicker: 'Training Log',
    logHeroTitle: '頉堧牗 搿滉犯 / 歆勴枆 靹柬劙',
    logHeroSubtitle: '鞕勲頃?瓿勴殟 頃鞚?鞛愲彊 鞝€鞛ロ晿瓿? 雼牓鞐愳劀 觳错伂鞚胳潉 氤措┌ 斓滉芳 頉堧牗 於旍劯毳?頇曥澑頃╇媹雼?',
    thisMonth: '鞚措矆 雼?,
    workoutDays: '頉堧牗鞚?,
    streak: '鞐办啀 觳错伂鞚?,
    days: '鞚?,
    monthLabel: '{year}雲?{month}鞗?,
    noTrainingToday: '鞚?雮犾潣 頉堧牗 旮半鞚?鞐嗢姷雼堧嫟',
    emptyLogDayTitle: '頉堧牗 搿滉犯臧€ 鞐嗢姷雼堧嫟',
    emptyLogDayMessage: '頉堧牗 瓿勴殟鞐愳劀 鞖措彊鞚?鞕勲頃橂┐ 鞚?雮犾鞐?鞛愲彊鞙茧 旮半霅╇媹雼?',
    progressTrend: '歆勴枆 於旍劯',
    lastFourWeeks: '斓滉芳 4欤?鞕勲 鞖措彊 於旍劯',
    completedTotal: '鞕勲 頃╆硠',
    trainingLogSyncFailed: '頉堧牗 搿滉犯 霃欔赴頇?鞁ろ尐',
  },
}
`

const BASE_TEXT = {
  search: '搜索',
  searchPlaceholder: '动作名称 / 肌群 / 要点',
  connecting: '连接中',
  apiOnline: 'API 在线',
  apiOffline: 'API 离线',
  unknown: '未知',
  backToLibrary: '返回动作库',
  addWrongBook: '加入易错本',
  removeWrongBook: '移出易错本',
  steps: '动作步骤',
  keyPoints: '核心要点',
  all: '全部',
  allExercises: '全部动作',
  wrongBook: '易错本',
  targetMuscles: '目标肌群',
  exerciseLibrary: 'Exercise Library',
  muscleMap: 'Muscle Map',
  target: 'Target',
  frontView: 'Front',
  backView: 'Back',
  front: '正面',
  back: '背面',
  exerciseCount: '{count} 个动作',
  searchingFor: '搜索：{keyword}',
  details: '详情',
  noBackend: '后端还没有连接',
  emptyWrongBook: '易错本为空',
  noMatches: '暂无匹配动作',
  backendHint: '启动 Django 服务后，动作库会自动加载。',
  searchHint: '换一个关键词，或切换到其他肌群。',
  emptyFilterHint: '这个肌群暂时没有动作。',
  wrongBookPlaceholder: '记录容易做错的地方',
  alreadyInWrongBook: '这个动作已经加入易错本。',
  wrongReason: '错误原因',
  masteryStatus: '掌握状态',
  saveWrongBook: '保存易错信息',
  wrongBookSaved: '易错信息已保存',
  wrongReviewTitle: '易错复盘',
  fixedThisTime: '这次没错',
  stillWrong: '仍然出错',
  reviewFixedSaved: '已记录一次纠正',
  reviewWrongSaved: '已记录一次错误',
  errorCount: '错误次数',
  successStreak: '连续纠正',
  wrongReason_form: '姿势不稳定',
  wrongReason_muscle: '发力感差',
  wrongReason_joint: '关节不舒服',
  wrongReason_weight: '重量过大',
  wrongReason_path: '动作轨迹错误',
  wrongReason_breathing: '呼吸节奏错误',
  mastery_unfixed: '未掌握',
  mastery_practicing: '练习中',
  mastery_mastered: '已掌握',
  noMuscleAction: '这个区域暂时没有对应动作',
  noExerciseText: '暂无动作说明',
  action: '动作',
  addedWrongBook: '已加入易错本',
  removedWrongBook: '已移出易错本',
  actionFailed: '操作失败',
  backendFailed: '后端连接失败',
  navLibrary: '动作库',
  navCorrection: '纠错中心',
  navPlans: '训练计划',
  navLogs: '训练日志',
  navTools: '工具',
  correctionHeroKicker: 'Correction Center',
  correctionHeroTitle: '易错动作纠正中心',
  correctionHeroSubtitle: '集中查看易错动作、错误原因和纠正建议，让训练计划更有针对性。',
  wrongTotal: '易错动作',
  unfixedCount: '未掌握',
  practicingCount: '练习中',
  masteredCount: '已掌握',
  reasonStats: '错误统计',
  reasonStatsTitle: '错误原因分布',
  reasonStatsSubtitle: '根据易错本自动汇总',
  correctionSuggestions: '纠正建议',
  suggestionTemplates: '原因对应模板',
  suggestionTemplatesSubtitle: '训练前可以先看对应提示',
  correctionCardsTitle: '待复盘动作',
  reviewCount: '复盘次数',
  correctionSuggestion: '纠正建议',
  noCorrectionTitle: '还没有易错动作',
  noCorrectionMessage: '在动作详情页加入易错本后，这里会显示统计和复盘建议。',
  wrongSuggestion_form: '先降低速度，用镜子或录像检查身体位置；每组前 2 次只关注稳定姿势。',
  wrongSuggestion_muscle: '减少重量，顶峰位置停 1 秒，把注意力放在目标肌群收缩，而不是完成次数。',
  wrongSuggestion_joint: '缩小动作幅度并检查关节角度；如果持续疼痛，换成更稳定的器械或暂停该动作。',
  wrongSuggestion_weight: '把重量下调 10-20%，保证每次动作幅度完整，再逐步加回重量。',
  wrongSuggestion_path: '用慢速离心控制轨迹，先做空杆或徒手版本，确认路径一致后再负重。',
  wrongSuggestion_breathing: '开始前吸气并收紧核心，发力阶段呼气；用固定节奏完成每一次重复。',
  selfCheckKicker: 'After Training',
  selfCheckTitle: '训练后自检',
  selfCheckSubtitle: '完成一组训练后回答这些问题，系统会帮你判断是否需要加入易错本。',
  resetSelfCheck: '重置自检',
  selfCheckYes: '是',
  selfCheckNo: '否',
  selfCheckUnsure: '不确定',
  selfCheckQuestion_form: '动作过程中身体是否稳定，没有明显晃动或代偿？',
  selfCheckQuestion_muscle: '目标肌肉是否有清晰发力感？',
  selfCheckQuestion_joint: '关节是否舒服，没有疼痛或异常压力？',
  selfCheckQuestion_weight: '当前重量是否可以被你稳定控制？',
  selfCheckQuestion_path: '动作轨迹和幅度是否每次都比较一致？',
  selfCheckQuestion_breathing: '呼吸节奏是否稳定，没有憋气或混乱？',
  selfCheckProgress: '已回答 {answered}/{total}',
  selfCheckInProgressTitle: '继续完成自检',
  selfCheckInProgressMessage: '回答完全部问题后，系统会给出更准确的建议。',
  selfCheckPassedTitle: '本次动作表现良好',
  selfCheckPassedMessage: '没有发现明显问题，可以继续保持这个动作质量。',
  selfCheckIssueTitle: '建议记录为：{reason}',
  addWrongBookFromSelfCheck: '按自检加入易错本',
  updateWrongBookFromSelfCheck: '按自检更新易错本',
  selfCheckNoteTemplate: '训练后自检：{issues}。系统建议错误原因：{reason}。',
  tool_calories_label: '卡路里',
  tool_calories_title: '卡路里计算器',
  tool_calories_subtitle: '根据基础代谢、活动水平和目标估算每日热量。',
  tool_macros_label: '宏量营养',
  tool_macros_title: '宏量营养计算器',
  tool_macros_subtitle: '按饮食策略拆分碳水、蛋白质和脂肪。',
  'tool_one-rm_label': '1RM',
  'tool_one-rm_title': '1RM 计算器',
  'tool_one-rm_subtitle': '输入重量和次数，估算最大单次力量。',
  planHeroKicker: 'Workout Planner',
  planHeroTitle: '训练计划生成器',
  planHeroSubtitle: '根据目标和每周频率自动组合一周计划，并记录完成进度。',
  todayWorkout: '今日训练',
  recoveryStretch: '恢复 / 拉伸',
  exerciseUnit: '{count} 个动作',
  planGoal: '训练目标',
  weeklyFrequency: '每周频率',
  resetCompletion: '重置完成记录',
  planType: '计划类型',
  trainingDays: '训练日',
  daysPerWeek: '{count} 天 / 周',
  activeRecoveryOtherDays: '其余时间安排主动恢复',
  weeklyExerciseCount: '周动作数',
  matchedFromLibrary: '来自当前动作库匹配',
  completionProgress: '完成进度',
  savedLocally: '本地浏览器保存',
  rest: '休息',
  completed: '完成',
  activeRecoveryTipsTitle: '主动恢复建议',
  activeRecoveryTips: '进行 20-30 分钟轻松步行、泡沫轴放松或拉伸，保证睡眠和补水。',
  setsByReps: '{sets} 组 × {reps}',
  viewExercise: '查看动作',
  planEmptyTitle: '当前动作库还没有匹配动作',
  planEmptyMessage: '请先启动后端并加载动作库，或切换其他目标/频率。',
  planNote_beginner: '基础动作优先，建立稳定动作模式。',
  planNote_hypertrophy: '中等次数和容量，兼顾泵感与恢复。',
  planNote_fatloss: '更高密度安排，兼顾力量和消耗。',
  planNote_strength: '低次数高强度，组间休息更充分。',
  repsRange: '{range} 次',
  restSeconds: '{range} 秒',
  restMinutes: '{range} 分钟',
  restActive: '主动恢复',
  restDayNote: '轻松有氧、拉伸、补水和睡眠。',
  training: '训练',
  planGoal_beginner: '新手入门',
  planGoal_beginner_description: '动作学习、基础体能、低压力进步。',
  planGoal_hypertrophy: '增肌塑形',
  planGoal_hypertrophy_description: '容量优先，覆盖主要肌群。',
  planGoal_fatloss: '减脂塑形',
  planGoal_fatloss_description: '提高训练密度和整体消耗。',
  planGoal_strength: '力量提升',
  planGoal_strength_description: '核心复合动作和更长休息。',
  frequencyOption: '{count} 天 / 周',
  logHeroKicker: 'Training Log',
  logHeroTitle: '训练日志 / 日历进度',
  logHeroSubtitle: '计划完成后自动写入日历，按月份查看训练日、连续天数和 28 天趋势。',
  thisMonth: '本月',
  workoutDays: '训练日',
  streak: '连续',
  days: '天',
  monthLabel: '{year} 年 {month} 月',
  noTrainingToday: '今天暂无训练',
  emptyLogDayTitle: '这天还没有训练记录',
  emptyLogDayMessage: '在训练计划里勾选完成动作后，这里会自动出现记录。',
  progressTrend: '进度趋势',
  lastFourWeeks: '最近 4 周完成趋势',
  completedTotal: '完成总数',
  trainingLogSyncFailed: '训练日志同步失败',
  basicInfo: '基础信息',
  male: '男',
  female: '女',
  age: '年龄',
  height: '身高',
  weight: '体重',
  activityLevel: '活动水平',
  activitySedentary: '久坐',
  activityLight: '轻度活动',
  activityModerate: '中等活动',
  activityHigh: '高活动量',
  activityAthlete: '运动员级别',
  goal: '目标',
  goalFatLoss: '减脂',
  goalMaintain: '维持',
  goalLeanGain: '精益增肌',
  goalFastGain: '快速增重',
  dailyCaloriesSuggestion: '每日热量建议',
  goalAdjustment: '目标调整',
  macroDistribution: '宏量分配',
  dailyCalories: '每日热量',
  mealsPerDay: '每日餐数',
  perDayUnit: '每日',
  macroBreakdown: '宏量拆分',
  carbs: '碳水',
  protein: '蛋白质',
  fat: '脂肪',
  perMeal: '每餐',
  liftingPerformance: '力量表现',
  repsCompleted: '完成次数',
  repsUnit: '次',
  liftedWeight: '重量',
  estimatedOneRm: '估算 1RM',
  macroPlan_balanced: '均衡',
  'macroPlan_low-fat': '低脂',
  'macroPlan_low-carb': '低碳',
  'macroPlan_high-protein': '高蛋白',
  monday: '周一',
  tuesday: '周二',
  wednesday: '周三',
  thursday: '周四',
  friday: '周五',
  saturday: '周六',
  sunday: '周日',
}

const UI_TEXT = {
  zh: BASE_TEXT,
  en: {
    ...BASE_TEXT,
    search: 'Search',
    searchPlaceholder: 'Exercise / muscle / cue',
    connecting: 'Connecting',
    apiOnline: 'API online',
    apiOffline: 'API offline',
    unknown: 'Unknown',
    backToLibrary: 'Back to library',
    addWrongBook: 'Add to mistake book',
    removeWrongBook: 'Remove from mistake book',
    steps: 'Instructions',
    keyPoints: 'Key points',
    all: 'All',
    allExercises: 'All exercises',
    wrongBook: 'Mistake book',
    targetMuscles: 'Target muscles',
    exerciseLibrary: 'Exercise Library',
    muscleMap: 'Muscle Map',
    target: 'Target',
    frontView: 'Front',
    backView: 'Back',
    front: 'Front',
    back: 'Back',
    exerciseCount: '{count} exercises',
    searchingFor: 'Search: {keyword}',
    details: 'Details',
    noBackend: 'Backend is not connected',
    emptyWrongBook: 'Mistake book is empty',
    noMatches: 'No matching exercises',
    backendHint: 'Start the Django service and exercises will load automatically.',
    searchHint: 'Try another keyword or switch to another muscle group.',
    emptyFilterHint: 'No exercises have been added for this muscle group yet.',
    wrongBookPlaceholder: 'Note common mistakes',
    alreadyInWrongBook: 'This exercise is already in the mistake book.',
    wrongReason: 'Error reason',
    masteryStatus: 'Mastery status',
    saveWrongBook: 'Save mistake info',
    wrongBookSaved: 'Mistake info saved',
    wrongReviewTitle: 'Mistake review',
    fixedThisTime: 'Fixed this time',
    stillWrong: 'Still wrong',
    reviewFixedSaved: 'Correction recorded',
    reviewWrongSaved: 'Mistake recorded',
    errorCount: 'Errors',
    successStreak: 'Success streak',
    wrongReason_form: 'Unstable form',
    wrongReason_muscle: 'Poor muscle activation',
    wrongReason_joint: 'Joint discomfort',
    wrongReason_weight: 'Too much weight',
    wrongReason_path: 'Wrong movement path',
    wrongReason_breathing: 'Breathing rhythm error',
    mastery_unfixed: 'Unfixed',
    mastery_practicing: 'Practicing',
    mastery_mastered: 'Mastered',
    noMuscleAction: 'No exercise is linked to this area yet',
    noExerciseText: 'No instructions yet',
    action: 'Exercise',
    addedWrongBook: 'Added to mistake book',
    removedWrongBook: 'Removed from mistake book',
    actionFailed: 'Action failed',
    backendFailed: 'Backend connection failed',
    navLibrary: 'Exercise Library',
    navCorrection: 'Correction Center',
    navPlans: 'Training Plan',
    navLogs: 'Training Log',
    navTools: 'Tools',
    correctionHeroKicker: 'Correction Center',
    correctionHeroTitle: 'Mistake Correction Center',
    correctionHeroSubtitle: 'Review mistake-book exercises, error reasons, and targeted correction cues in one focused place.',
    wrongTotal: 'Mistakes',
    unfixedCount: 'Unfixed',
    practicingCount: 'Practicing',
    masteredCount: 'Mastered',
    reasonStats: 'Error stats',
    reasonStatsTitle: 'Reason distribution',
    reasonStatsSubtitle: 'Summarized from the mistake book',
    correctionSuggestions: 'Correction cues',
    suggestionTemplates: 'Reason templates',
    suggestionTemplatesSubtitle: 'Read the matching cue before training',
    correctionCardsTitle: 'Review queue',
    reviewCount: 'Reviews',
    correctionSuggestion: 'Correction cue',
    noCorrectionTitle: 'No mistake exercises yet',
    noCorrectionMessage: 'Add an exercise to the mistake book from its detail page to see stats and correction cues here.',
    wrongSuggestion_form: 'Slow the movement down and check body position with a mirror or video. Focus only on stable form for the first two reps.',
    wrongSuggestion_muscle: 'Reduce the load, pause for one second at peak contraction, and focus on the target muscle instead of chasing reps.',
    wrongSuggestion_joint: 'Shorten the range and check joint alignment. If discomfort continues, use a more stable machine or pause this exercise.',
    wrongSuggestion_weight: 'Lower the load by 10-20%, keep every rep full and controlled, then build the weight back gradually.',
    wrongSuggestion_path: 'Control the eccentric slowly, rehearse with bodyweight or an empty bar, then add load after the path is consistent.',
    wrongSuggestion_breathing: 'Inhale and brace before the rep, exhale during effort, and keep the same rhythm across all repetitions.',
    selfCheckKicker: 'After Training',
    selfCheckTitle: 'Post-training self-check',
    selfCheckSubtitle: 'Answer these questions after a set. The system will suggest whether this exercise should go into the mistake book.',
    resetSelfCheck: 'Reset check',
    selfCheckYes: 'Yes',
    selfCheckNo: 'No',
    selfCheckUnsure: 'Unsure',
    selfCheckQuestion_form: 'Was your body stable without obvious swaying or compensation?',
    selfCheckQuestion_muscle: 'Could you clearly feel the target muscle working?',
    selfCheckQuestion_joint: 'Did your joints feel comfortable without pain or abnormal pressure?',
    selfCheckQuestion_weight: 'Could you control the current weight steadily?',
    selfCheckQuestion_path: 'Was the movement path and range consistent on each rep?',
    selfCheckQuestion_breathing: 'Was your breathing rhythm stable without holding your breath or losing rhythm?',
    selfCheckProgress: 'Answered {answered}/{total}',
    selfCheckInProgressTitle: 'Keep checking',
    selfCheckInProgressMessage: 'Answer all questions to get a more accurate suggestion.',
    selfCheckPassedTitle: 'This set looks good',
    selfCheckPassedMessage: 'No obvious issue was reported. Keep this movement quality.',
    selfCheckIssueTitle: 'Suggested reason: {reason}',
    addWrongBookFromSelfCheck: 'Add from self-check',
    updateWrongBookFromSelfCheck: 'Update from self-check',
    selfCheckNoteTemplate: 'Post-training self-check: {issues}. Suggested error reason: {reason}.',
    tool_calories_label: 'Calories',
    tool_calories_title: 'Calorie Calculator',
    tool_calories_subtitle: 'Estimate daily calories from BMR, activity level, and goal.',
    tool_macros_label: 'Macros',
    tool_macros_title: 'Macro Calculator',
    tool_macros_subtitle: 'Split carbs, protein, and fat by nutrition strategy.',
    'tool_one-rm_label': '1RM',
    'tool_one-rm_title': '1RM Calculator',
    'tool_one-rm_subtitle': 'Enter weight and reps to estimate your one-rep max.',
    planHeroKicker: 'Workout Planner',
    planHeroTitle: 'Training Plan Generator',
    planHeroSubtitle: 'Build a weekly plan from the exercise library based on your goal and weekly frequency, then track completion.',
    todayWorkout: "Today's workout",
    recoveryStretch: 'Recovery / Mobility',
    exerciseUnit: '{count} exercises',
    planGoal: 'Training goal',
    weeklyFrequency: 'Weekly frequency',
    resetCompletion: 'Reset completion records',
    planType: 'Plan type',
    trainingDays: 'Training days',
    daysPerWeek: '{count} days / week',
    activeRecoveryOtherDays: 'Use the remaining days for active recovery',
    weeklyExerciseCount: 'Weekly exercises',
    matchedFromLibrary: 'Matched from the current library',
    completionProgress: 'Completion progress',
    savedLocally: 'Saved in this browser',
    rest: 'Rest',
    completed: 'Completed',
    activeRecoveryTipsTitle: 'Active recovery tips',
    activeRecoveryTips: 'Do 20-30 minutes of easy walking, foam rolling, or stretching. Prioritize sleep and hydration to recover for the next session.',
    setsByReps: '{sets} sets × {reps}',
    viewExercise: 'View exercise',
    planEmptyTitle: 'No matching exercises in the current library',
    planEmptyMessage: 'Start the backend and load the exercise library, or switch to another goal/frequency.',
    planNote_beginner: 'Prioritize clean movement patterns and steady practice.',
    planNote_hypertrophy: 'Moderate reps and volume, balancing muscle stimulus and recovery.',
    planNote_fatloss: 'Higher training density while keeping movement quality.',
    planNote_strength: 'Lower reps, heavier work, and longer rest between sets.',
    repsRange: '{range} reps',
    restSeconds: '{range} sec',
    restMinutes: '{range} min',
    restActive: 'Active recovery',
    restDayNote: 'Easy cardio, mobility, hydration, and sleep.',
    training: 'Training',
    planGoal_beginner: 'Beginner',
    planGoal_beginner_description: 'Learn movement patterns and build base fitness.',
    planGoal_hypertrophy: 'Hypertrophy',
    planGoal_hypertrophy_description: 'Volume-first training for major muscle groups.',
    planGoal_fatloss: 'Fat loss',
    planGoal_fatloss_description: 'Increase density and overall energy output.',
    planGoal_strength: 'Strength',
    planGoal_strength_description: 'Compound lifts with longer rest.',
    frequencyOption: '{count} days / week',
    logHeroKicker: 'Training Log',
    logHeroTitle: 'Training Log / Calendar Progress',
    logHeroSubtitle: 'Completed plan items sync to the calendar with monthly training days, streaks, and 28-day trends.',
    thisMonth: 'This month',
    workoutDays: 'Workout days',
    streak: 'Streak',
    days: 'days',
    monthLabel: '{year}-{month}',
    noTrainingToday: 'No training today',
    emptyLogDayTitle: 'No record for this day',
    emptyLogDayMessage: 'Check off exercises in the plan and they will appear here.',
    progressTrend: 'Progress trend',
    lastFourWeeks: 'Last 4 weeks',
    completedTotal: 'Completed total',
    trainingLogSyncFailed: 'Training log sync failed',
    basicInfo: 'Basic information',
    male: 'Male',
    female: 'Female',
    age: 'Age',
    height: 'Height',
    weight: 'Weight',
    activityLevel: 'Activity level',
    activitySedentary: 'Sedentary',
    activityLight: 'Light activity',
    activityModerate: 'Moderate activity',
    activityHigh: 'High activity',
    activityAthlete: 'Athlete level',
    goal: 'Goal',
    goalFatLoss: 'Fat loss',
    goalMaintain: 'Maintain weight',
    goalLeanGain: 'Lean muscle gain',
    goalFastGain: 'Fast weight gain',
    dailyCaloriesSuggestion: 'Daily calorie target',
    goalAdjustment: 'Goal adjustment',
    macroDistribution: 'Macro distribution',
    dailyCalories: 'Daily calories',
    mealsPerDay: 'Meals per day',
    perDayUnit: 'per day',
    macroBreakdown: 'Macro breakdown',
    carbs: 'Carbs',
    protein: 'Protein',
    fat: 'Fat',
    perMeal: 'per meal',
    liftingPerformance: 'Lifting performance',
    repsCompleted: 'Reps completed',
    repsUnit: 'reps',
    liftedWeight: 'Weight',
    estimatedOneRm: 'Estimated 1RM',
    macroPlan_balanced: 'Balanced',
    'macroPlan_low-fat': 'Low fat',
    'macroPlan_low-carb': 'Low carb',
    'macroPlan_high-protein': 'High protein',
    monday: 'Mon',
    tuesday: 'Tue',
    wednesday: 'Wed',
    thursday: 'Thu',
    friday: 'Fri',
    saturday: 'Sat',
    sunday: 'Sun',
  },
  ko: {
    ...BASE_TEXT,
    search: '검색',
    searchPlaceholder: '운동명 / 근육 / 포인트',
    connecting: '연결 중',
    apiOnline: 'API 온라인',
    apiOffline: 'API 오프라인',
    unknown: '알 수 없음',
    backToLibrary: '운동 라이브러리로 돌아가기',
    addWrongBook: '실수 노트에 추가',
    removeWrongBook: '실수 노트에서 제거',
    steps: '운동 순서',
    keyPoints: '핵심 포인트',
    all: '전체',
    allExercises: '전체 운동',
    wrongBook: '실수 노트',
    targetMuscles: '목표 근육',
    exerciseLibrary: '운동 라이브러리',
    muscleMap: '근육 지도',
    target: '목표',
    frontView: '정면',
    backView: '후면',
    front: '정면',
    back: '후면',
    exerciseCount: '{count}개 운동',
    searchingFor: '검색: {keyword}',
    details: '상세',
    noBackend: '백엔드가 연결되지 않았습니다',
    emptyWrongBook: '실수 노트가 비어 있습니다',
    noMatches: '일치하는 운동이 없습니다',
    backendHint: 'Django 서비스를 실행하면 운동 라이브러리가 자동으로 로드됩니다.',
    searchHint: '다른 키워드를 입력하거나 다른 근육 그룹을 선택해 보세요.',
    emptyFilterHint: '이 근육 그룹에는 아직 운동이 없습니다.',
    wrongBookPlaceholder: '자주 틀리는 부분을 기록하세요',
    alreadyInWrongBook: '이미 실수 노트에 추가된 운동입니다.',
    wrongReason: '오류 원인',
    masteryStatus: '숙련 상태',
    saveWrongBook: '실수 정보 저장',
    wrongBookSaved: '실수 정보가 저장되었습니다',
    wrongReviewTitle: '실수 복습',
    fixedThisTime: '이번엔 괜찮았어요',
    stillWrong: '아직 실수했어요',
    reviewFixedSaved: '수정 기록을 저장했습니다',
    reviewWrongSaved: '실수 기록을 저장했습니다',
    errorCount: '실수 횟수',
    successStreak: '연속 수정',
    wrongReason_form: '자세가 불안정함',
    wrongReason_muscle: '자극이 잘 안 느껴짐',
    wrongReason_joint: '관절이 불편함',
    wrongReason_weight: '중량이 너무 무거움',
    wrongReason_path: '동작 궤적 오류',
    wrongReason_breathing: '호흡 리듬 오류',
    mastery_unfixed: '미숙련',
    mastery_practicing: '연습 중',
    mastery_mastered: '숙련됨',
    noMuscleAction: '이 부위에 연결된 운동이 아직 없습니다',
    noExerciseText: '운동 설명이 없습니다',
    action: '운동',
    addedWrongBook: '실수 노트에 추가했습니다',
    removedWrongBook: '실수 노트에서 제거했습니다',
    actionFailed: '작업 실패',
    backendFailed: '백엔드 연결 실패',
    navLibrary: '운동 라이브러리',
    navCorrection: '교정 센터',
    navPlans: '훈련 계획',
    navLogs: '훈련 기록',
    navTools: '도구',
    correctionHeroKicker: '교정 센터',
    correctionHeroTitle: '실수 운동 교정 센터',
    correctionHeroSubtitle: '실수 노트의 운동, 오류 원인, 맞춤 교정 팁을 한곳에서 확인합니다.',
    wrongTotal: '실수 운동',
    unfixedCount: '미숙련',
    practicingCount: '연습 중',
    masteredCount: '숙련됨',
    reasonStats: '오류 통계',
    reasonStatsTitle: '오류 원인 분포',
    reasonStatsSubtitle: '실수 노트를 기준으로 자동 집계',
    correctionSuggestions: '교정 팁',
    suggestionTemplates: '원인별 템플릿',
    suggestionTemplatesSubtitle: '훈련 전에 해당 팁을 확인하세요',
    correctionCardsTitle: '복습할 운동',
    reviewCount: '복습 횟수',
    correctionSuggestion: '교정 제안',
    noCorrectionTitle: '아직 실수 운동이 없습니다',
    noCorrectionMessage: '운동 상세 페이지에서 실수 노트에 추가하면 이곳에 통계와 교정 팁이 표시됩니다.',
    wrongSuggestion_form: '속도를 낮추고 거울이나 영상으로 자세를 확인하세요. 첫 2회는 안정적인 자세에만 집중합니다.',
    wrongSuggestion_muscle: '중량을 줄이고 수축 지점에서 1초 멈추며, 반복 횟수보다 목표 근육의 자극에 집중하세요.',
    wrongSuggestion_joint: '가동 범위를 줄이고 관절 정렬을 확인하세요. 불편함이 계속되면 더 안정적인 머신으로 바꾸거나 중단합니다.',
    wrongSuggestion_weight: '중량을 10-20% 낮추고 모든 반복을 완전하고 안정적으로 수행한 뒤 천천히 다시 올리세요.',
    wrongSuggestion_path: '천천히 내리며 궤적을 통제하고, 맨몸이나 빈 바부터 연습한 뒤 경로가 일정해지면 중량을 추가하세요.',
    wrongSuggestion_breathing: '반복 전 숨을 들이마시고 코어를 고정한 뒤, 힘을 쓰는 구간에서 내쉬며 일정한 리듬을 유지하세요.',
    selfCheckKicker: '훈련 후',
    selfCheckTitle: '훈련 후 자가 점검',
    selfCheckSubtitle: '세트를 마친 뒤 질문에 답하면 실수 노트에 추가할 필요가 있는지 시스템이 제안합니다.',
    resetSelfCheck: '점검 초기화',
    selfCheckYes: '예',
    selfCheckNo: '아니요',
    selfCheckUnsure: '잘 모르겠음',
    selfCheckQuestion_form: '동작 중 몸이 안정적이고 흔들림이나 보상이 크지 않았나요?',
    selfCheckQuestion_muscle: '목표 근육의 자극을 분명히 느꼈나요?',
    selfCheckQuestion_joint: '관절이 편안했고 통증이나 비정상적인 압박이 없었나요?',
    selfCheckQuestion_weight: '현재 중량을 안정적으로 통제할 수 있었나요?',
    selfCheckQuestion_path: '동작 궤적과 가동 범위가 반복마다 일정했나요?',
    selfCheckQuestion_breathing: '호흡 리듬이 안정적이고 숨을 참거나 흐트러지지 않았나요?',
    selfCheckProgress: '{answered}/{total} 답변 완료',
    selfCheckInProgressTitle: '자가 점검을 계속하세요',
    selfCheckInProgressMessage: '모든 질문에 답하면 더 정확한 제안을 받을 수 있습니다.',
    selfCheckPassedTitle: '이번 세트는 양호합니다',
    selfCheckPassedMessage: '뚜렷한 문제가 보고되지 않았습니다. 현재 동작 품질을 유지하세요.',
    selfCheckIssueTitle: '추천 오류 원인: {reason}',
    addWrongBookFromSelfCheck: '자가 점검으로 추가',
    updateWrongBookFromSelfCheck: '자가 점검으로 업데이트',
    selfCheckNoteTemplate: '훈련 후 자가 점검: {issues}. 추천 오류 원인: {reason}.',
    tool_calories_label: '칼로리',
    tool_calories_title: '칼로리 계산기',
    tool_calories_subtitle: '기초대사량, 활동 수준, 목표를 바탕으로 일일 열량을 계산합니다.',
    tool_macros_label: '매크로',
    tool_macros_title: '매크로 영양소 계산기',
    tool_macros_subtitle: '탄수화물, 단백질, 지방을 식단 전략에 맞춰 나눕니다.',
    'tool_one-rm_label': '1RM',
    'tool_one-rm_title': '1RM 계산기',
    'tool_one-rm_subtitle': '중량과 반복 횟수로 1회 최대 중량을 추정합니다.',
    planHeroKicker: '운동 계획',
    planHeroTitle: '운동 계획 생성기',
    planHeroSubtitle: '목표와 주간 빈도에 맞춰 운동 라이브러리에서 주간 계획을 만들고 완료율을 기록합니다.',
    todayWorkout: '오늘의 운동',
    recoveryStretch: '회복 / 가동성',
    exerciseUnit: '{count}개 운동',
    planGoal: '훈련 목표',
    weeklyFrequency: '주간 빈도',
    resetCompletion: '완료 기록 초기화',
    planType: '계획 유형',
    trainingDays: '훈련일',
    daysPerWeek: '주 {count}일',
    activeRecoveryOtherDays: '나머지 날은 능동 회복으로 배치',
    weeklyExerciseCount: '주간 운동 수',
    matchedFromLibrary: '현재 운동 라이브러리에서 매칭',
    completionProgress: '완료 진행률',
    savedLocally: '이 브라우저에 저장됨',
    rest: '휴식',
    completed: '완료',
    activeRecoveryTipsTitle: '능동 회복 팁',
    activeRecoveryTips: '가벼운 걷기, 폼롤러, 스트레칭을 20-30분 진행하고 수면과 수분 섭취를 챙기세요.',
    setsByReps: '{sets}세트 × {reps}',
    viewExercise: '운동 보기',
    planEmptyTitle: '현재 라이브러리에 맞는 운동이 없습니다',
    planEmptyMessage: '백엔드를 실행해 운동 라이브러리를 불러오거나 다른 목표/빈도를 선택하세요.',
    planNote_beginner: '기본 동작을 우선하고 안정적인 움직임을 만듭니다.',
    planNote_hypertrophy: '중간 반복수와 볼륨으로 자극과 회복을 함께 고려합니다.',
    planNote_fatloss: '운동 품질을 유지하면서 훈련 밀도를 높입니다.',
    planNote_strength: '낮은 반복수와 충분한 휴식으로 힘을 키웁니다.',
    repsRange: '{range}회',
    restSeconds: '{range}초',
    restMinutes: '{range}분',
    restActive: '능동 회복',
    restDayNote: '가벼운 유산소, 스트레칭, 수분 섭취와 수면.',
    training: '훈련',
    planGoal_beginner: '초급자',
    planGoal_beginner_description: '동작을 익히고 기초 체력을 만듭니다.',
    planGoal_hypertrophy: '근비대',
    planGoal_hypertrophy_description: '주요 근육군을 볼륨 중심으로 훈련합니다.',
    planGoal_fatloss: '체지방 감량',
    planGoal_fatloss_description: '훈련 밀도와 전체 소모량을 높입니다.',
    planGoal_strength: '근력 향상',
    planGoal_strength_description: '복합 운동과 긴 휴식을 중심으로 구성합니다.',
    frequencyOption: '주 {count}일',
    logHeroKicker: '훈련 기록',
    logHeroTitle: '훈련 기록 / 캘린더 진행도',
    logHeroSubtitle: '계획에서 완료한 운동이 캘린더에 자동 기록되며 월간 훈련일, 연속 일수, 28일 추세를 확인할 수 있습니다.',
    thisMonth: '이번 달',
    workoutDays: '훈련일',
    streak: '연속',
    days: '일',
    monthLabel: '{year}년 {month}월',
    noTrainingToday: '오늘 훈련 기록 없음',
    emptyLogDayTitle: '이 날의 기록이 없습니다',
    emptyLogDayMessage: '훈련 계획에서 운동을 완료하면 여기에 자동으로 기록됩니다.',
    progressTrend: '진행 추세',
    lastFourWeeks: '최근 4주 추세',
    completedTotal: '완료 합계',
    trainingLogSyncFailed: '훈련 기록 동기화 실패',
    basicInfo: '기본 정보',
    male: '남성',
    female: '여성',
    age: '나이',
    height: '키',
    weight: '체중',
    activityLevel: '활동 수준',
    activitySedentary: '좌식 생활',
    activityLight: '가벼운 활동',
    activityModerate: '중간 활동',
    activityHigh: '높은 활동량',
    activityAthlete: '선수 수준',
    goal: '목표',
    goalFatLoss: '체지방 감량',
    goalMaintain: '체중 유지',
    goalLeanGain: '린 매스 증가',
    goalFastGain: '빠른 증량',
    dailyCaloriesSuggestion: '일일 칼로리 목표',
    goalAdjustment: '목표 조정',
    macroDistribution: '매크로 분배',
    dailyCalories: '일일 칼로리',
    mealsPerDay: '하루 식사 수',
    perDayUnit: '하루',
    macroBreakdown: '매크로 분석',
    carbs: '탄수화물',
    protein: '단백질',
    fat: '지방',
    perMeal: '끼니당',
    liftingPerformance: '리프팅 기록',
    repsCompleted: '완료 반복',
    repsUnit: '회',
    liftedWeight: '중량',
    estimatedOneRm: '예상 1RM',
    macroPlan_balanced: '균형형',
    'macroPlan_low-fat': '저지방',
    'macroPlan_low-carb': '저탄수',
    'macroPlan_high-protein': '고단백',
    monday: '월',
    tuesday: '화',
    wednesday: '수',
    thursday: '목',
    friday: '금',
    saturday: '토',
    sunday: '일',
  },
}

const MUSCLE_LABELS_OLD = String.raw`
  zh: {
    chest: '鑳搁儴',
    'front-delts': '鑲╁墠鏉?,
    'side-delts': '鑲╀腑鏉?,
    biceps: '鑲变簩澶磋倢',
    'forearms-front': '灏忚噦',
    abs: '鑵硅倢',
    'thighs-front': '澶ц吙',
    'calves-front': '灏忚吙',
    traps: '鏂滄柟鑲?,
    erectors: '绔栬剨鑲?,
    lats: '鑳岄様鑲?,
    'rear-delts': '鑲╁悗鏉?,
    triceps: '鑲变笁澶磋倢',
    'forearms-back': '灏忚噦',
    glutes: '鑷€澶ц倢',
    'thighs-back': '澶ц吙',
    'calves-back': '灏忚吙',
  },
  en: {
    chest: 'Chest',
    'front-delts': 'Front delts',
    'side-delts': 'Side delts',
    biceps: 'Biceps',
    'forearms-front': 'Forearms',
    abs: 'Abs',
    'thighs-front': 'Thighs',
    'calves-front': 'Calves',
    traps: 'Traps',
    erectors: 'Erector spinae',
    lats: 'Lats',
    'rear-delts': 'Rear delts',
    triceps: 'Triceps',
    'forearms-back': 'Forearms',
    glutes: 'Glutes',
    'thighs-back': 'Thighs',
    'calves-back': 'Calves',
  },
  ko: {
    chest: '臧€鞀?,
    'front-delts': '鞝勲┐ 鞏搓龚',
    'side-delts': '旄‰┐ 鞏搓龚',
    biceps: '鞚措憪攴?,
    'forearms-front': '鞝勳檮攴?,
    abs: '氤店芳',
    'thighs-front': '項堧矃歆€',
    'calves-front': '膦呾晞毽?,
    traps: '鞀闺攴?,
    erectors: '觳欖稊旮半攴?,
    lats: '甏戨鞍攴?,
    'rear-delts': '頉勲┐ 鞏搓龚',
    triceps: '靷茧憪攴?,
    'forearms-back': '鞝勳檮攴?,
    glutes: '霊旉芳',
    'thighs-back': '項堧矃歆€',
    'calves-back': '膦呾晞毽?,
  },
}
`

const MUSCLE_LABELS = {
  zh: {
    chest: '胸部',
    'front-delts': '肩前束',
    'side-delts': '肩中束',
    biceps: '肱二头肌',
    'forearms-front': '小臂',
    abs: '腹肌',
    'thighs-front': '大腿',
    'calves-front': '小腿',
    traps: '斜方肌',
    erectors: '竖脊肌',
    lats: '背阔肌',
    'rear-delts': '肩后束',
    triceps: '肱三头肌',
    'forearms-back': '小臂',
    glutes: '臀大肌',
    'thighs-back': '大腿',
    'calves-back': '小腿',
  },
  en: {
    chest: 'Chest',
    'front-delts': 'Front delts',
    'side-delts': 'Side delts',
    biceps: 'Biceps',
    'forearms-front': 'Forearms',
    abs: 'Abs',
    'thighs-front': 'Thighs',
    'calves-front': 'Calves',
    traps: 'Traps',
    erectors: 'Erector spinae',
    lats: 'Lats',
    'rear-delts': 'Rear delts',
    triceps: 'Triceps',
    'forearms-back': 'Forearms',
    glutes: 'Glutes',
    'thighs-back': 'Thighs',
    'calves-back': 'Calves',
  },
  ko: {
    chest: '가슴',
    'front-delts': '전면 삼각근',
    'side-delts': '측면 삼각근',
    biceps: '이두근',
    'forearms-front': '전완근',
    abs: '복근',
    'thighs-front': '허벅지',
    'calves-front': '종아리',
    traps: '승모근',
    erectors: '척추기립근',
    lats: '광배근',
    'rear-delts': '후면 삼각근',
    triceps: '삼두근',
    'forearms-back': '전완근',
    glutes: '둔근',
    'thighs-back': '허벅지',
    'calves-back': '종아리',
  },
}

export default {
  data() {
    return {
      exercises: [],
      wrongBookIds: [],
      wrongBookRaw: [],
      currentView: 'library',
      currentFilter: 'all',
      selectedExercise: null,
      wrongBookNote: '',
      wrongBookReason: 'form',
      wrongBookStatus: 'unfixed',
      selfCheckAnswers: {},
      searchTerm: '',
      apiStatus: 'loading',
      toastMessage: '',
      toastTimer: null,
      frontBodyChart: null,
      backBodyChart: null,
      currentLanguage: localStorage.getItem('gym-wiki-language') || 'zh',
      isLanguageMenuOpen: false,
      languageOptions: LANGUAGES,
      muscleFilters: MUSCLE_FILTERS,
      tools: TOOL_META,
      activeTool: 'calories',
      planGoals: PLAN_GOALS,
      planFrequencies: PLAN_FREQUENCIES,
      planForm: {
        goal: 'hypertrophy',
        frequency: 4,
      },
      activePlanDayIndex: Math.max(0, ((new Date().getDay() + 6) % 7)),
      completedPlanExercises: loadStoredPlanCompletion(),
      trainingLogMonth: new Date().toISOString().slice(0, 7),
      trainingLogs: [],
      trainingMonthSummary: {},
      selectedLogDate: new Date().toISOString().slice(0, 10),
      selectedTrainingLog: null,
      trainingLogStats: [],
      trainingLogStatsSummary: {},
      trainingLogLoading: false,
      macroPlans: MACRO_PLANS,
      calorieForm: {
        gender: 'male',
        units: 'metric',
        age: 18,
        height: 170,
        weight: 70,
        activity: 1.2,
        goal: 0,
      },
      macroForm: {
        plan: 'balanced',
        calories: 2000,
        meals: 3,
      },
      oneRmForm: {
        units: 'kg',
        reps: 5,
        weight: 45.36,
      },
    }
  },
  computed: {
    currentLanguageOption() {
      return LANGUAGES.find((language) => language.id === this.currentLanguage) || LANGUAGES[0]
    },
    localizedTools() {
      return TOOL_META.map((tool) => ({
        ...tool,
        label: this.t(`tool_${tool.id}_label`),
        title: this.t(`tool_${tool.id}_title`),
        subtitle: this.t(`tool_${tool.id}_subtitle`),
      }))
    },
    localizedPlanGoals() {
      return PLAN_GOALS.map((goal) => ({
        ...goal,
        label: this.t(`planGoal_${goal.id}`),
        description: this.t(`planGoal_${goal.id}_description`),
      }))
    },
    localizedPlanFrequencies() {
      return PLAN_FREQUENCIES.map((option) => ({
        ...option,
        label: this.t('frequencyOption', { count: option.value }),
      }))
    },
    localizedWrongReasons() {
      return WRONG_REASON_OPTIONS.map((option) => ({
        ...option,
        label: this.t(`wrongReason_${option.id}`),
      }))
    },
    localizedMasteryStatuses() {
      return MASTERY_STATUS_OPTIONS.map((option) => ({
        ...option,
        label: this.t(`mastery_${option.id}`),
      }))
    },
    localizedSelfCheckQuestions() {
      return SELF_CHECK_QUESTIONS.map((question) => ({
        ...question,
        label: this.t(`selfCheckQuestion_${question.id}`),
      }))
    },
    selfCheckAnswerOptions() {
      return [
        { id: 'yes', label: this.t('selfCheckYes') },
        { id: 'no', label: this.t('selfCheckNo') },
        { id: 'unsure', label: this.t('selfCheckUnsure') },
      ]
    },
    selfCheckAnsweredCount() {
      return this.localizedSelfCheckQuestions.filter((question) => this.selfCheckAnswers[question.id]).length
    },
    selfCheckCompleted() {
      return this.selfCheckAnsweredCount === this.localizedSelfCheckQuestions.length
    },
    selfCheckIssueQuestions() {
      return this.localizedSelfCheckQuestions.filter((question) => {
        const answer = this.selfCheckAnswers[question.id]
        return answer === 'no' || answer === 'unsure'
      })
    },
    selfCheckHasIssue() {
      return this.selfCheckIssueQuestions.length > 0
    },
    selfCheckSuggestedReason() {
      return this.selfCheckIssueQuestions[0]?.reason || 'form'
    },
    selfCheckResultTitle() {
      if (!this.selfCheckHasIssue) {
        return this.selfCheckCompleted ? this.t('selfCheckPassedTitle') : this.t('selfCheckInProgressTitle')
      }
      return this.t('selfCheckIssueTitle', { reason: this.wrongReasonLabel(this.selfCheckSuggestedReason) })
    },
    selfCheckResultMessage() {
      if (!this.selfCheckHasIssue) {
        return this.selfCheckCompleted ? this.t('selfCheckPassedMessage') : this.t('selfCheckInProgressMessage')
      }
      return this.wrongReasonSuggestion(this.selfCheckSuggestedReason)
    },
    activeWrongBookRecord() {
      return this.selectedExercise ? this.wrongBookRecordForExercise(this.selectedExercise.id) : null
    },
    wrongBookRecordsDetailed() {
      const statusOrder = {
        unfixed: 0,
        practicing: 1,
        mastered: 2,
      }
      return this.wrongBookRaw
        .map((record) => {
          const exercise = this.exercises.find((item) => Number(item.id) === Number(record.exercise_id))
          return {
            ...record,
            exercise,
            reasonLabel: this.wrongReasonLabel(record.error_category),
            statusLabel: this.masteryStatusLabel(record.mastery_status),
            suggestion: this.wrongReasonSuggestion(record.error_category),
          }
        })
        .sort((a, b) => {
          const statusDiff = (statusOrder[a.mastery_status] ?? 3) - (statusOrder[b.mastery_status] ?? 3)
          if (statusDiff) return statusDiff
          return (b.error_count || 0) - (a.error_count || 0)
        })
    },
    wrongBookSummary() {
      return this.wrongBookRaw.reduce(
        (summary, record) => {
          const status = record.mastery_status || 'unfixed'
          summary.total += 1
          if (summary[status] !== undefined) summary[status] += 1
          return summary
        },
        { total: 0, unfixed: 0, practicing: 0, mastered: 0 },
      )
    },
    wrongReasonStats() {
      return this.localizedWrongReasons.map((reason) => ({
        ...reason,
        count: this.wrongBookRaw.filter((record) => (record.error_category || 'form') === reason.id).length,
      }))
    },
    wrongReasonMax() {
      return Math.max(1, ...this.wrongReasonStats.map((item) => item.count))
    },
    correctionSuggestionTemplates() {
      return this.localizedWrongReasons.map((reason) => ({
        ...reason,
        text: this.wrongReasonSuggestion(reason.id),
      }))
    },
    localizedMacroPlans() {
      return MACRO_PLANS.map((plan) => ({
        ...plan,
        label: this.t(`macroPlan_${plan.id}`),
      }))
    },
    activeToolMeta() {
      return this.localizedTools.find((tool) => tool.id === this.activeTool) || this.localizedTools[0]
    },
    currentPlanGoal() {
      return this.localizedPlanGoals.find((goal) => goal.id === this.planForm.goal) || this.localizedPlanGoals[0]
    },
    currentPlanFrequency() {
      return this.localizedPlanFrequencies.find((option) => option.value === Number(this.planForm.frequency)) || this.localizedPlanFrequencies[1]
    },
    weekLabels() {
      return ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'].map((day) => this.t(day))
    },
    currentMonthLabel() {
      const [year, month] = this.trainingLogMonth.split('-').map(Number)
      return this.t('monthLabel', { year, month })
    },
    calendarDays() {
      const [year, month] = this.trainingLogMonth.split('-').map(Number)
      const first = new Date(year, month - 1, 1)
      const startOffset = (first.getDay() + 6) % 7
      const start = new Date(year, month - 1, 1 - startOffset)
      const logMap = this.trainingLogs.reduce((map, log) => {
        map[log.date] = log
        return map
      }, {})
      return Array.from({ length: 42 }, (_, index) => {
        const date = new Date(start)
        date.setDate(start.getDate() + index)
        const iso = this.formatDateISO(date)
        return {
          key: iso,
          date: iso,
          day: date.getDate(),
          inMonth: date.getMonth() === month - 1,
          log: logMap[iso],
        }
      })
    },
    selectedLogItems() {
      return (this.selectedTrainingLog?.items || []).map((item) => this.localizeLogItem(item))
    },
    selectedLogTitle() {
      return this.selectedTrainingLog ? this.localizeLogTitle(this.selectedTrainingLog) : this.t('noTrainingToday')
    },
    statsMax() {
      return Math.max(1, ...this.trainingLogStats.map((point) => point.completed_count || 0))
    },
    planTrainingIndexes() {
      const map = {
        3: [0, 2, 4],
        4: [0, 1, 3, 4],
        5: [0, 1, 2, 3, 4],
      }
      return map[this.currentPlanFrequency.value] || map[4]
    },
    generatedPlan() {
      const splits = PLAN_SPLITS[this.planForm.goal]?.[this.currentPlanFrequency.value] || PLAN_SPLITS.hypertrophy[4]
      let splitCursor = 0
      return this.weekLabels.map((weekday, index) => {
        const isTrainingDay = this.planTrainingIndexes.includes(index)
        if (!isTrainingDay) {
          return {
            id: this.planForm.goal + '-' + this.currentPlanFrequency.value + '-' + index + '-rest',
            weekday,
            title: this.t('restActive'),
            note: this.t('restDayNote'),
            rest: true,
            exercises: [],
          }
        }

        const split = splits[splitCursor % splits.length]
        splitCursor += 1
        const exercises = this.buildPlanExercises(split, index)
        return {
          id: this.planForm.goal + '-' + this.currentPlanFrequency.value + '-' + index + '-' + split.groups.join('-'),
          weekday,
          title: this.planDayTitle(split),
          note: this.planGoalNote(this.planForm.goal),
          rest: false,
          groups: split.groups,
          exercises,
        }
      })
    },
    activePlanDay() {
      return this.generatedPlan[this.activePlanDayIndex] || this.generatedPlan[0]
    },
    todayPlanDay() {
      const todayIndex = (new Date().getDay() + 6) % 7
      return this.generatedPlan[todayIndex]
    },
    activePlanProgress() {
      if (!this.activePlanDay || this.activePlanDay.rest || !this.activePlanDay.exercises.length) return 0
      return Math.round((this.completedCountForDay(this.activePlanDay) / this.activePlanDay.exercises.length) * 100)
    },
    planWeeklyTotal() {
      return this.generatedPlan.reduce((total, day) => total + day.exercises.length, 0)
    },
    planCompletedTotal() {
      return this.generatedPlan.reduce((total, day) => total + this.completedCountForDay(day), 0)
    },
    calorieResult() {
      const weightKg = this.calorieForm.units === 'metric' ? this.calorieForm.weight : this.calorieForm.weight * 0.453592
      const heightCm = this.calorieForm.units === 'metric' ? this.calorieForm.height : this.calorieForm.height * 2.54
      const base = 10 * weightKg + 6.25 * heightCm - 5 * this.calorieForm.age
      const bmr = Math.round(base + (this.calorieForm.gender === 'male' ? 5 : -161))
      const tdee = Math.round(bmr * this.calorieForm.activity)
      return {
        bmr,
        tdee,
        target: Math.max(1000, Math.round(tdee + this.calorieForm.goal)),
      }
    },
    selectedMacroPlan() {
      return this.localizedMacroPlans.find((plan) => plan.id === this.macroForm.plan) || this.localizedMacroPlans[0]
    },
    macroResult() {
      const meals = Math.max(1, Number(this.macroForm.meals) || 1)
      const calories = Math.max(0, Number(this.macroForm.calories) || 0)
      return {
        carbs: Math.round(((calories * this.selectedMacroPlan.carbs) / 100 / 4) / meals),
        protein: Math.round(((calories * this.selectedMacroPlan.protein) / 100 / 4) / meals),
        fat: Math.round(((calories * this.selectedMacroPlan.fat) / 100 / 9) / meals),
      }
    },
    oneRmResult() {
      const reps = Math.max(1, Math.min(30, Number(this.oneRmForm.reps) || 1))
      const weight = Math.max(0, Number(this.oneRmForm.weight) || 0)
      if (reps === 1) return Math.round(weight)
      return Math.round(weight * (36 / (37 - reps)))
    },
    oneRmPercentages() {
      return [50, 55, 60, 65, 70, 75, 80, 85, 90, 95].map((percent) => ({
        percent,
        weight: Math.round((this.oneRmResult * percent) / 100),
      }))
    },
    apiStatusText() {
      const labels = {
        loading: this.t('connecting'),
        online: this.t('apiOnline'),
        offline: this.t('apiOffline'),
      }
      return labels[this.apiStatus] || this.t('unknown')
    },
    activeMeta() {
      if (this.selectedExercise) {
        return this.detailGroups[0] || { label: this.t('targetMuscles'), color: '#1d4ed8' }
      }
      if (this.currentFilter === 'wrongbook') return { label: this.t('wrongBook'), color: '#dc2626' }
      if (this.currentFilter === 'all') return { label: this.t('allExercises'), color: '#1d4ed8' }
      const filter = FILTER_BY_ID[this.currentFilter]
      return filter ? { ...filter, label: this.filterLabel(filter.id) } : { label: this.t('allExercises'), color: '#1d4ed8' }
    },
    frontFilters() {
      return this.muscleFilters.filter((filter) => filter.side === 'front')
    },
    backFilters() {
      return this.muscleFilters.filter((filter) => filter.side === 'back')
    },
    libraryTitle() {
      if (this.currentFilter === 'wrongbook') return this.t('wrongBook')
      if (this.currentFilter === 'all') return this.t('allExercises')
      return this.activeMeta.label
    },
    displayedExercises() {
      let list = this.exercises
      const hasSearch = Boolean(this.searchTerm.trim())

      if (this.currentFilter === 'wrongbook') {
        list = list.filter((exercise) => this.wrongBookIds.includes(exercise.id))
      } else if (this.currentFilter !== 'all' && !hasSearch) {
        list = list.filter((exercise) => this.getExerciseFineGroups(exercise).includes(this.currentFilter))
      }

      const searchTerms = this.expandSearchTerms(this.searchTerm)
      const targetGroups = this.searchTargetGroups(this.searchTerm)
      if (targetGroups.length) {
        const targetSet = new Set(targetGroups)
        list = list.filter((exercise) => this.getExerciseFineGroups(exercise).some((groupId) => targetSet.has(groupId)))
      }

      if (searchTerms.length) {
        list = list.filter((exercise) => {
          const text = this.exerciseSearchText(exercise)
          return searchTerms.some((term) => text.includes(term))
        })
      }

      return list
    },
    emptyTitle() {
      if (this.apiStatus === 'offline') return this.t('noBackend')
      if (this.currentFilter === 'wrongbook') return this.t('emptyWrongBook')
      return this.t('noMatches')
    },
    emptyMessage() {
      if (this.apiStatus === 'offline') return this.t('backendHint')
      if (this.searchTerm) return this.t('searchHint')
      return this.t('emptyFilterHint')
    },
    detailGroups() {
      if (!this.selectedExercise) return []
      return this.getExerciseFineGroups(this.selectedExercise)
        .map((id) => {
          const group = FILTER_BY_ID[id]
          return group ? { ...group, label: this.filterLabel(id) } : null
        })
        .filter(Boolean)
    },
    detailGroupLabel() {
      return this.detailGroups.map((group) => group.label).join(' / ') || this.t('targetMuscles')
    },
  },
  watch: {
    currentFilter() {
      this.updateBodyChartHighlights()
    },
    selectedExercise() {
      this.$nextTick(() => this.initBodyCharts())
    },
  },
  async mounted() {
    this.$nextTick(() => this.initBodyCharts())
    await this.loadExercises()
    await this.fetchWrongBookList()
    await this.loadTrainingLogs()
    this.updateBodyChartHighlights()
  },
  beforeUnmount() {
    this.destroyBodyCharts()
  },
  methods: {
    t(key, params = {}) {
      const dictionary = UI_TEXT[this.currentLanguage] || UI_TEXT.zh
      const fallback = UI_TEXT.zh[key] || key
      return String(dictionary[key] || fallback).replace(/\{(\w+)\}/g, (_, name) => params[name] ?? '')
    },
    wrongBookRecordForExercise(exerciseId) {
      return this.wrongBookRaw.find((item) => Number(item.exercise_id) === Number(exerciseId)) || null
    },
    wrongReasonLabel(reasonId) {
      return this.t(`wrongReason_${reasonId || 'form'}`)
    },
    masteryStatusLabel(statusId) {
      return this.t(`mastery_${statusId || 'unfixed'}`)
    },
    wrongReasonSuggestion(reasonId) {
      return this.t(`wrongSuggestion_${reasonId || 'form'}`)
    },
    setSelfCheckAnswer(questionId, answer) {
      this.selfCheckAnswers = {
        ...this.selfCheckAnswers,
        [questionId]: answer,
      }
    },
    resetSelfCheck() {
      this.selfCheckAnswers = {}
    },
    stripGeneratedSelfCheckNote(note) {
      return String(note || '')
        .split(/\r?\n/)
        .filter((line) => {
          const trimmed = line.trim()
          return trimmed && !SELF_CHECK_NOTE_PREFIXES.some((prefix) => trimmed.startsWith(prefix))
        })
        .join('\n')
        .trim()
    },
    hasGeneratedSelfCheckNote(note) {
      return String(note || '')
        .split(/\r?\n/)
        .some((line) => SELF_CHECK_NOTE_PREFIXES.some((prefix) => line.trim().startsWith(prefix)))
    },
    selfCheckQuestionLabel(questionId, languageId = this.currentLanguage) {
      const dictionary = UI_TEXT[languageId] || UI_TEXT.zh
      return dictionary[`selfCheckQuestion_${questionId}`] || UI_TEXT.zh[`selfCheckQuestion_${questionId}`] || ''
    },
    detectStoredSelfCheckIssueIds(note) {
      const text = String(note || '')
      const languageIds = Object.keys(UI_TEXT)
      const detected = SELF_CHECK_QUESTIONS
        .filter((question) => languageIds.some((languageId) => {
          const label = this.selfCheckQuestionLabel(question.id, languageId)
          return label && text.includes(label)
        }))
        .map((question) => question.id)
      return detected.length ? detected : [this.wrongBookReason || 'form']
    },
    buildSelfCheckNote(issueIds = null, reasonId = this.selfCheckSuggestedReason) {
      const ids = issueIds || this.selfCheckIssueQuestions.map((question) => question.id)
      const issueLabels = ids
        .map((id) => this.selfCheckQuestionLabel(id))
        .filter(Boolean)
        .join(' / ')
      return this.t('selfCheckNoteTemplate', {
        issues: issueLabels,
        reason: this.wrongReasonLabel(reasonId),
      })
    },
    syncSelfCheckNoteLanguage() {
      const hasCurrentCheck = this.selfCheckHasIssue
      const hasStoredCheck = this.hasGeneratedSelfCheckNote(this.wrongBookNote)
      if (!hasCurrentCheck && !hasStoredCheck) return

      const issueIds = hasCurrentCheck
        ? this.selfCheckIssueQuestions.map((question) => question.id)
        : this.detectStoredSelfCheckIssueIds(this.wrongBookNote)
      const reasonId = hasCurrentCheck ? this.selfCheckSuggestedReason : (this.wrongBookReason || issueIds[0] || 'form')
      const manualNote = this.stripGeneratedSelfCheckNote(this.wrongBookNote)
      const selfCheckNote = this.buildSelfCheckNote(issueIds, reasonId)
      this.wrongBookNote = manualNote ? `${manualNote}\n${selfCheckNote}` : selfCheckNote
    },
    async applySelfCheckToWrongBook() {
      if (!this.selectedExercise || !this.selfCheckHasIssue) return
      this.wrongBookReason = this.selfCheckSuggestedReason
      this.wrongBookStatus = 'unfixed'
      this.syncSelfCheckNoteLanguage()

      if (this.isInWrongBook(this.selectedExercise.id)) {
        await this.updateWrongBookRecord(this.selectedExercise)
      } else {
        await this.toggleWrongBook(this.selectedExercise)
      }
    },
    reasonBarWidth(count) {
      return `${Math.max(6, Math.round((Number(count || 0) / this.wrongReasonMax) * 100))}%`
    },
    openCorrectionExercise(exercise) {
      if (!exercise) return
      this.currentView = 'library'
      this.$nextTick(() => {
        this.initBodyCharts()
        this.openDetail(exercise)
      })
    },
    groupIdFromLabel(label) {
      const compact = String(label || '').trim().toLowerCase().replace(/\s+/g, '')
      if (!compact) return ''

      const directAliases = {
        chest: 'chest',
        pectorals: 'chest',
        triceps: 'triceps',
        biceps: 'biceps',
        abs: 'abs',
        lats: 'lats',
        glutes: 'glutes',
        traps: 'traps',
        forearms: 'forearms-front',
        thighs: 'thighs-front',
        calves: 'calves-front',
        frontdelts: 'front-delts',
        sidedelts: 'side-delts',
        reardelts: 'rear-delts',
        erectorspinae: 'erectors',
      }
      if (directAliases[compact]) return directAliases[compact]

      return this.muscleFilters.find((filter) => {
        const labels = [
          filter.id,
          filter.label,
          MUSCLE_LABELS.zh[filter.id],
          MUSCLE_LABELS.en[filter.id],
          MUSCLE_LABELS.ko[filter.id],
        ]
        return labels.some((candidate) => String(candidate || '').trim().toLowerCase().replace(/\s+/g, '') === compact)
      })?.id || ''
    },
    localizeMuscleLabel(label) {
      const groupId = this.groupIdFromLabel(label)
      return groupId ? this.filterLabel(groupId) : label
    },
    localizeStoredReps(value) {
      const text = String(value || '').trim()
      const range = text.match(/\d+(?:\s*-\s*\d+)?/)?.[0]?.replace(/\s+/g, '') || text
      return range ? this.t('repsRange', { range }) : text
    },
    localizeStoredRest(value) {
      const text = String(value || '').trim()
      const range = text.match(/\d+(?:\s*-\s*\d+)?/)?.[0]?.replace(/\s+/g, '') || text
      if (!range) return text
      if (/min|分钟|분/.test(text.toLowerCase())) return this.t('restMinutes', { range })
      return this.t('restSeconds', { range })
    },
    localizeLogItem(item) {
      const groupId = this.groupIdFromLabel(item.focus_label) || this.getExerciseFineGroups(item.exercise_detail || {})[0]
      return {
        ...item,
        localizedFocusLabel: groupId ? this.filterLabel(groupId) : item.focus_label,
        displayReps: this.localizeStoredReps(item.reps),
        displayRest: this.localizeStoredRest(item.rest),
      }
    },
    localizeLogTitle(log) {
      const storedTitle = String(log?.title || '').trim()
      if (storedTitle) {
        const translated = storedTitle
          .split(/\s*\+\s*|\s*\/\s*/)
          .map((part) => this.localizeMuscleLabel(part.trim()))
          .filter(Boolean)
        if (translated.length) return translated.join(' + ')
      }

      const groups = []
      ;(log?.items || []).forEach((item) => {
        const groupId = this.groupIdFromLabel(item.focus_label) || this.getExerciseFineGroups(item.exercise_detail || {})[0]
        if (groupId && !groups.includes(groupId)) groups.push(groupId)
      })
      return groups.slice(0, 2).map((groupId) => this.filterLabel(groupId)).join(' + ') || this.t('training')
    },
    setView(view) {
      this.currentView = view
      if (view === 'tools' || view === 'plans' || view === 'logs' || view === 'correction') {
        this.selectedExercise = null
        this.destroyBodyCharts()
        if (view === 'logs') this.loadTrainingLogs()
      } else {
        this.$nextTick(() => this.initBodyCharts())
      }
    },
    setLanguage(languageId) {
      this.currentLanguage = languageId
      this.isLanguageMenuOpen = false
      localStorage.setItem('gym-wiki-language', languageId)
      this.syncSelfCheckNoteLanguage()
    },
    setActivePlanDay(index) {
      this.activePlanDayIndex = index
    },
    planDayTitle(split) {
      const groups = split.groups
        .slice(0, 2)
        .map((groupId) => this.filterLabel(groupId))
        .filter(Boolean)
      return groups.join(' + ') || this.t('training')
    },
    planGoalNote(goalId) {
      const notes = {
        beginner: this.t('planNote_beginner'),
        hypertrophy: this.t('planNote_hypertrophy'),
        fatloss: this.t('planNote_fatloss'),
        strength: this.t('planNote_strength'),
      }
      return notes[goalId] || notes.hypertrophy
    },
    planSetRule(goalId) {
      const rules = {
        beginner: { sets: 3, reps: this.t('repsRange', { range: '10-12' }), rest: this.t('restSeconds', { range: '60-90' }) },
        hypertrophy: { sets: 4, reps: this.t('repsRange', { range: '8-12' }), rest: this.t('restSeconds', { range: '60-90' }) },
        fatloss: { sets: 3, reps: this.t('repsRange', { range: '12-15' }), rest: this.t('restSeconds', { range: '30-60' }) },
        strength: { sets: 5, reps: this.t('repsRange', { range: '3-6' }), rest: this.t('restMinutes', { range: '2-3' }) },
      }
      return rules[goalId] || rules.hypertrophy
    },
    buildPlanExercises(split, dayIndex) {
      const rule = this.planSetRule(this.planForm.goal)
      const perDayLimit = this.planForm.goal === 'fatloss' ? 5 : 4
      return this.pickExercisesForGroups(split.groups, perDayLimit).map((exercise, index) => {
        const groups = this.getExerciseFineGroups(exercise)
        const focusId = groups.find((group) => split.groups.includes(group)) || groups[0]
        return {
          key: this.planForm.goal + '-' + this.currentPlanFrequency.value + '-' + dayIndex + '-' + exercise.id + '-' + index,
          exercise,
          focusLabel: focusId ? this.filterLabel(focusId) : this.primaryGroupLabel(exercise),
          sets: rule.sets,
          reps: rule.reps,
          rest: rule.rest,
        }
      })
    },
    pickExercisesForGroups(groups, limit = 4) {
      const selected = []
      groups.forEach((groupId) => {
        const match = this.exercises
          .filter((exercise) => !selected.some((item) => item.id === exercise.id))
          .filter((exercise) => this.getExerciseFineGroups(exercise).includes(groupId))
          .sort((a, b) => this.exercisePlanScore(b, groupId) - this.exercisePlanScore(a, groupId))[0]
        if (match) selected.push(match)
      })

      if (selected.length < limit) {
        const extras = this.exercises
          .filter((exercise) => !selected.some((item) => item.id === exercise.id))
          .filter((exercise) => this.getExerciseFineGroups(exercise).some((groupId) => groups.includes(groupId)))
          .sort((a, b) => this.exercisePlanScore(b, groups[0]) - this.exercisePlanScore(a, groups[0]))
        selected.push(...extras.slice(0, limit - selected.length))
      }

      return selected.slice(0, limit)
    },
    exercisePlanScore(exercise, groupId) {
      const text = this.exerciseText(exercise)
      const wrongRecord = this.wrongBookRecordForExercise(exercise.id)
      let score = 0
      if (this.getExerciseFineGroups(exercise).includes(groupId)) score += 10
      if (wrongRecord?.mastery_status === 'unfixed') score += 8
      if (wrongRecord?.mastery_status === 'practicing') score += 5
      if (wrongRecord?.priority_remind && wrongRecord?.mastery_status !== 'mastered') score += 2
      if (/barbell|bench|squat|deadlift|row|pull.?up|press|lunge/i.test(text)) score += 4
      if (/machine|cable|dumbbell/i.test(text)) score += 2
      if (exercise.video) score += 1
      return score
    },
    planExerciseKey(day, item) {
      return day.id + '::' + item.exercise.id
    },
    isPlanExerciseDone(day, item) {
      return Boolean(this.completedPlanExercises[this.planExerciseKey(day, item)])
    },
    async togglePlanExercise(day, item) {
      const key = this.planExerciseKey(day, item)
      const next = { ...this.completedPlanExercises }
      const willBeDone = !next[key]
      if (next[key]) {
        delete next[key]
      } else {
        next[key] = true
      }
      this.completedPlanExercises = next
      localStorage.setItem('gym-wiki-plan-completion', JSON.stringify(next))
      await this.recordTrainingLogItem(day, item, willBeDone)
    },
    completedCountForDay(day) {
      return day.exercises.filter((item) => this.isPlanExerciseDone(day, item)).length
    },
    resetPlanProgress() {
      this.completedPlanExercises = {}
      localStorage.removeItem('gym-wiki-plan-completion')
        this.showToast(this.currentLanguage === 'en' ? 'Plan completion has been reset' : this.currentLanguage === 'ko' ? '훈련 완료 기록을 초기화했습니다' : '训练计划完成记录已重置')
    },
    openPlanExercise(exercise) {
      this.currentView = 'library'
      this.openDetail(exercise)
    },
    filterLabel(filterId) {
      return MUSCLE_LABELS[this.currentLanguage]?.[filterId] || MUSCLE_LABELS.zh[filterId] || FILTER_BY_ID[filterId]?.label || filterId
    },
    initBodyCharts() {
      this.destroyBodyCharts()
      const frontHost = this.$refs.frontBodyMap
      const backHost = this.$refs.backBodyMap
      if (!frontHost || !backHost) return

      this.frontBodyChart = new BodyChart(frontHost, this.makeBodyChartOptions(ViewSide.FRONT))
      this.backBodyChart = new BodyChart(backHost, this.makeBodyChartOptions(ViewSide.BACK))
      this.updateBodyChartHighlights()
    },
    destroyBodyCharts() {
      this.frontBodyChart?.destroy()
      this.backBodyChart?.destroy()
      this.frontBodyChart = null
      this.backBodyChart = null
    },
    makeBodyChartOptions(view) {
      return {
        view,
        bodyState: this.buildBodyState(),
        showViewLabel: false,
        ariaLabel: view === ViewSide.FRONT ? this.t('front') : this.t('back'),
        onMuscleClick: (id) => this.handleBodyMuscleClick(id),
      }
    },
    handleBodyMuscleClick(muscleId) {
      const filterId = MUSCLE_ID_TO_FILTER[muscleId]
      if (!filterId) {
        this.showToast(this.t('noMuscleAction'))
        return
      }
      if (this.selectedExercise) {
        this.selectedExercise = null
      }
      this.selectFilter(filterId)
    },
    buildBodyState() {
      const groupIds = this.selectedExercise
        ? this.getExerciseFineGroups(this.selectedExercise)
        : this.currentFilter === 'all' || this.currentFilter === 'wrongbook'
          ? []
          : [this.currentFilter]

      return groupIds.reduce((state, groupId) => {
        const group = FILTER_BY_ID[groupId]
        if (!group) return state
        group.muscles.forEach((muscleId) => {
          state[muscleId] = { intensity: 8, selected: true }
        })
        return state
      }, {})
    },
    updateBodyChartHighlights() {
      const bodyState = this.buildBodyState()
      this.frontBodyChart?.update({ bodyState })
      this.backBodyChart?.update({ bodyState })
    },
    async loadExercises() {
      this.apiStatus = 'loading'
      try {
        const res = await axios.get(`${API_BASE}/api/exercises/?t=${Date.now()}`)
        const exercises = Array.isArray(res.data) ? res.data : res.data.results || []
        this.exercises = exercises.map((exercise) => ({
          ...exercise,
          fineGroups: this.resolveExerciseFineGroups(exercise),
        }))
        this.apiStatus = 'online'
      } catch (error) {
        this.apiStatus = 'offline'
        this.exercises = []
      }
    },
    async fetchWrongBookList() {
      try {
        const res = await axios.get(`${API_BASE}/api/wrong-book/list/?t=${Date.now()}`)
        if (res.data && res.data.code === 200) {
          this.wrongBookRaw = res.data.data || []
          this.wrongBookIds = this.wrongBookRaw.map((item) => item.exercise_id)
        }
      } catch (error) {
        this.wrongBookRaw = []
        this.wrongBookIds = []
      }
    },
    formatDateISO(date) {
      const year = date.getFullYear()
      const month = String(date.getMonth() + 1).padStart(2, '0')
      const day = String(date.getDate()).padStart(2, '0')
      return `${year}-${month}-${day}`
    },
    planDayDate(day) {
      const index = this.generatedPlan.findIndex((planDay) => planDay.id === day.id)
      const today = new Date()
      const monday = new Date(today)
      monday.setDate(today.getDate() - ((today.getDay() + 6) % 7))
      monday.setHours(0, 0, 0, 0)
      const date = new Date(monday)
      date.setDate(monday.getDate() + Math.max(0, index))
      return this.formatDateISO(date)
    },
    async recordTrainingLogItem(day, item, done) {
      try {
        const res = await axios.post(`${API_BASE}/api/training-log/record/`, {
          date: this.planDayDate(day),
          weekday: day.weekday,
          title: day.title,
          note: day.note,
          plan_goal: this.planForm.goal,
          plan_frequency: this.currentPlanFrequency.value,
          total_count: day.exercises.length,
          item: {
            key: this.planExerciseKey(day, item),
            exercise_id: item.exercise.id,
            exercise_name: item.exercise.name,
            focus_label: item.focusLabel,
            sets: item.sets,
            reps: item.reps,
            rest: item.rest,
            done,
          },
        })
        if (res.data?.code === 200) {
          await this.loadTrainingLogs()
          if (this.currentView === 'logs') {
            this.selectedLogDate = this.planDayDate(day)
            await this.loadTrainingLogDetail(this.selectedLogDate)
          }
        }
      } catch (error) {
        this.showToast(this.t('trainingLogSyncFailed'))
      }
    },
    async loadTrainingLogs() {
      this.trainingLogLoading = true
      try {
        const [monthRes, statsRes] = await Promise.all([
          axios.get(`${API_BASE}/api/training-log/month/?month=${this.trainingLogMonth}&t=${Date.now()}`),
          axios.get(`${API_BASE}/api/training-log/stats/?days=28&t=${Date.now()}`),
        ])
        if (monthRes.data?.code === 200) {
          this.trainingLogs = monthRes.data.data || []
          this.trainingMonthSummary = monthRes.data.summary || {}
        }
        if (statsRes.data?.code === 200) {
          this.trainingLogStats = statsRes.data.data || []
          this.trainingLogStatsSummary = statsRes.data.summary || {}
        }
        await this.loadTrainingLogDetail(this.selectedLogDate)
      } catch (error) {
        this.trainingLogs = []
        this.trainingLogStats = []
      } finally {
        this.trainingLogLoading = false
      }
    },
    async loadTrainingLogDetail(date) {
      try {
        const res = await axios.get(`${API_BASE}/api/training-log/detail/?date=${date}&t=${Date.now()}`)
        this.selectedTrainingLog = res.data?.code === 200 ? res.data.data : null
      } catch (error) {
        this.selectedTrainingLog = null
      }
    },
    async selectCalendarDay(date) {
      this.selectedLogDate = date
      await this.loadTrainingLogDetail(date)
    },
    async shiftTrainingMonth(offset) {
      const [year, month] = this.trainingLogMonth.split('-').map(Number)
      const next = new Date(year, month - 1 + offset, 1)
      this.trainingLogMonth = this.formatDateISO(next).slice(0, 7)
      await this.loadTrainingLogs()
    },
    trendBarHeight(count) {
      return `${Math.max(8, Math.round((count / this.statsMax) * 100))}%`
    },
    selectFilter(filterId) {
      this.currentFilter = filterId
      if (filterId !== 'wrongbook') this.selectedExercise = null
    },
    getExerciseFineGroups(exercise) {
      if (Array.isArray(exercise.fineGroups)) return exercise.fineGroups
      return this.resolveExerciseFineGroups(exercise)
    },
    resolveExerciseFineGroups(exercise) {
      const name = String(exercise.name || '').toLowerCase()
      const category = this.normalizeCategory(exercise.category)
      const primaryMuscles = this.extractMuscleLine(exercise.key_points, 'Primary muscles')
      const groups = []

      const add = (id) => {
        if (!groups.includes(id)) groups.push(id)
      }

      if (EXERCISE_GROUP_OVERRIDES[name]) {
        EXERCISE_GROUP_OVERRIDES[name].forEach(add)
        return groups
      }

      const priorityGroups = this.mapNamePriorityGroups(name)
      if (priorityGroups.length) {
        priorityGroups.forEach(add)
        return groups
      }

      if (primaryMuscles.length) {
        this.mapPrimaryMusclesToGroups(primaryMuscles, name).forEach(add)
      } else {
        this.mapLegacyExerciseToGroups(category, name).forEach(add)
      }

      if (!groups.length) {
        const fallback = {
          chest: 'chest',
          back: 'lats',
          shoulders: 'front-delts',
          abs: 'abs',
          legs: 'thighs-front',
          arms: 'biceps',
        }
        add(fallback[category] || 'chest')
      }

      return groups
    },
    extractMuscleLine(text, label) {
      const source = String(text || '')
      const pattern = new RegExp(`${label}:\\s*([^\\n\\r]+)`, 'i')
      const match = source.match(pattern)
      if (!match) return []
      return match[1]
        .split(',')
        .map((item) => item.trim().toLowerCase())
        .filter((item) => item && item !== 'none')
    },
    mapPrimaryMusclesToGroups(primaryMuscles, name) {
      const groups = []
      const has = (...muscles) => muscles.some((muscle) => primaryMuscles.includes(muscle))
      const add = (id) => {
        if (!groups.includes(id)) groups.push(id)
      }

      if (has('chest')) add('chest')
      if (has('shoulders')) add(this.shoulderGroupFromName(name))
      if (has('biceps')) add('biceps')
      if (has('triceps')) add('triceps')
      if (has('forearms')) {
        add('forearms-front')
        add('forearms-back')
      }
      if (has('traps')) add('traps')
      if (has('lower back')) add('erectors')
      if (has('lats', 'middle back')) add('lats')
      if (has('abdominals')) add('abs')
      if (has('glutes')) add('glutes')
      if (has('hamstrings')) add('thighs-back')
      if (has('quadriceps', 'adductors', 'abductors')) {
        add('thighs-front')
        if (/squat|lunge|leg press/.test(name)) add('glutes')
      }
      if (has('calves')) {
        add('calves-front')
        add('calves-back')
      }

      return groups
    },
    mapNamePriorityGroups(name) {
      if (/bench press|push-?up|fly|flye|pec deck|chest press/.test(name)) return ['chest']
      if (/squat|lunge|leg press|hack squat|step-?up/.test(name)) return ['thighs-front', 'glutes']
      if (/leg curl|hamstring|romanian|stiff-legged/.test(name)) return ['thighs-back', 'glutes']
      if (/deadlift/.test(name)) return ['thighs-back', 'glutes', 'erectors']
      if (/calf|calves/.test(name)) return ['calves-front', 'calves-back']
      if (/knee raise|leg raise|hip raise|crunch|plank|sit-?up|oblique/.test(name)) return ['abs']
      if (/pull ups?|pull-up|chin-up|pulldown|lat|row/.test(name)) return ['lats']
      if (/shrug/.test(name)) return ['traps']
      if (/back extension|hyperextension|good morning/.test(name)) return ['erectors']
      if (/rear lateral|rear delt|reverse fly|face pull|band pull apart|pull apart/.test(name)) return ['rear-delts']
      if (/side lateral|side laterals|lateral raise|deltoid raise|arm circles|upright row/.test(name)) return ['side-delts']
      if (/shoulder press|overhead press|front raise|front delt|military press|arnold/.test(name)) return ['front-delts']
      if (/triceps|pushdown|skullcrusher/.test(name)) return ['triceps']
      if (/biceps|curl/.test(name)) return ['biceps']
      if (/wrist|forearm|grip|pinch|pronation|supination/.test(name)) return ['forearms-front', 'forearms-back']
      return []
    },
    mapLegacyExerciseToGroups(category, name) {
      const priorityGroups = this.mapNamePriorityGroups(name)
      if (priorityGroups.length) return priorityGroups

      const fallback = {
        chest: ['chest'],
        back: ['lats'],
        shoulders: [this.shoulderGroupFromName(name)],
        abs: ['abs'],
        legs: ['thighs-front'],
        arms: ['biceps'],
      }
      return fallback[category] || []
    },
    shoulderGroupFromName(name) {
      if (/rear lateral|rear delt|reverse fly|face pull|band pull apart|pull apart/.test(name)) return 'rear-delts'
      if (/side lateral|side laterals|lateral raise|deltoid raise|arm circles|upright/.test(name)) return 'side-delts'
      if (/front raise|front delt/.test(name)) return 'front-delts'
      return 'front-delts'
    },
    expandSearchTerms(value) {
      const raw = String(value || '').trim().toLowerCase()
      if (!raw) return []

      const compact = raw.replace(/\s+/g, '')
      const terms = new Set([raw, compact])
      raw.split(/[\s,锛屻€?]+/).forEach((part) => {
        if (part) terms.add(part)
      })

      ;[...SEARCH_SYNONYMS, ...SEARCH_ACTION_SYNONYMS].forEach(({ aliases, keywords }) => {
        const aliasesLower = aliases.map((alias) => alias.toLowerCase())
        const keywordsLower = keywords.map((keyword) => keyword.toLowerCase())
        const matched = [...aliasesLower, ...keywordsLower].some((term) => {
          const termCompact = term.replace(/\s+/g, '')
          return raw.includes(term) || compact.includes(termCompact) || term.includes(raw) || termCompact.includes(compact)
        })

        if (matched) {
          aliasesLower.forEach((alias) => terms.add(alias))
          keywordsLower.forEach((keyword) => {
            terms.add(keyword)
            terms.add(keyword.replace(/\s+/g, ''))
          })
        }
      })

      return [...terms].filter((term) => term.length > 0)
    },
    searchTargetGroups(value) {
      const raw = String(value || '').trim().toLowerCase()
      if (!raw) return []
      const compact = raw.replace(/\s+/g, '')
      const matchedGroups = new Set()
      const rules = [
        { groups: ['chest'], terms: ['胸', '胸部', '胸肌', '卧推', '俯卧撑', '夹胸', '飞鸟', '가슴', '벤치 프레스', '푸시업', '플라이', 'chest', 'pectorals', 'bench press', 'benchpress', 'fly', 'flies'] },
        { groups: ['lats', 'traps', 'erectors', 'rear-delts'], terms: ['背', '背部', '등', 'back'] },
        { groups: ['lats'], terms: ['背阔肌', '引体向上', '下拉', '划船', '광배근', '풀업', '풀다운', '로우', 'lats', 'lat', 'pull up', 'pullup', 'pull-up', 'pulldown', 'row'] },
        { groups: ['traps'], terms: ['斜方肌', '上背', '耸肩', '승모근', '슈러그', 'traps', 'trapezius', 'shrug'] },
        { groups: ['erectors'], terms: ['竖脊肌', '下背', '腰背', '척추기립근', '허리', 'erector', 'lower back', 'back extension'] },
        { groups: ['front-delts', 'side-delts', 'rear-delts'], terms: ['肩', '肩部', '三角肌', '어깨', '삼각근', 'shoulder', 'shoulders', 'delts', 'deltoids'] },
        { groups: ['front-delts'], terms: ['肩前束', '前束', '前肩', '전면 삼각근', '프론트 레이즈', 'front delts', 'frontdelts', 'front deltoid', 'anterior deltoid', 'front raise'] },
        { groups: ['side-delts'], terms: ['肩中束', '中束', '侧肩', '측면 삼각근', '레터럴 레이즈', 'side delts', 'sidedelts', 'lateral deltoid', 'lateral raise', 'side raise'] },
        { groups: ['rear-delts'], terms: ['肩后束', '后束', '后肩', '후면 삼각근', '리어 델트', '리버스 플라이', '페이스 풀', 'rear delts', 'reardelts', 'posterior deltoid', 'reverse fly', 'face pull'] },
        { groups: ['biceps'], terms: ['二头', '肱二头肌', '弯举', '이두근', '컬', 'biceps', 'curl'] },
        { groups: ['triceps'], terms: ['三头', '肱三头肌', '臂屈伸', '下压', '삼두근', '익스텐션', '푸시다운', 'triceps', 'pushdown', 'skullcrusher'] },
        { groups: ['forearms-front', 'forearms-back'], terms: ['小臂', '前臂', '握力', '手腕', '전완근', '손목', '그립', 'forearm', 'forearms', 'wrist', 'grip'] },
        { groups: ['abs'], terms: ['腹', '腹部', '腹肌', '核心', '卷腹', '举腿', '平板支撑', '복근', '코어', '크런치', '레그 레이즈', '니 레이즈', '플랭크', 'abs', 'abdominals', 'core', 'crunch', 'leg raise', 'legraise', 'knee raise', 'kneeraise', 'plank'] },
        { groups: ['thighs-front', 'thighs-back', 'glutes', 'calves-front', 'calves-back'], terms: ['腿', '腿部', '하체', 'legs'] },
        { groups: ['thighs-front', 'thighs-back'], terms: ['大腿', '股四头肌', '腘绳肌', '深蹲', '箭步蹲', '腿举', '腿弯举', '허벅지', '대퇴사두근', '햄스트링', '스쿼트', '런지', '레그 프레스', '레그 컬', 'thigh', 'thighs', 'quadriceps', 'quads', 'hamstrings', 'squat', 'lunge', 'leg press', 'legpress', 'leg curl', 'legcurl'] },
        { groups: ['glutes'], terms: ['臀', '臀部', '臀大肌', '臀桥', '둔근', '엉덩이', '힙 쓰러스트', '브리지', 'glutes', 'gluteus', 'hip thrust', 'hipthrust', 'bridge'] },
        { groups: ['calves-front', 'calves-back'], terms: ['小腿', '提踵', '종아리', '카프 레이즈', 'calf', 'calves', 'calf raise', 'calfraise'] },
      ]
      /*
        {
          groups: ['chest'],
          terms: ['鑳?, '鑳搁儴', '鑳歌倢', '鍗ф帹', '澶硅兏', '椋為笩', 'chest', 'pectorals', 'bench press', 'benchpress', 'fly', 'flies'],
        },
        {
          groups: ['lats', 'traps', 'erectors', 'rear-delts'],
          terms: ['鑳?, '鑳岄儴', 'back'],
        },
        {
          groups: ['lats'],
          terms: ['鑳岄様鑲?, '寮曚綋鍚戜笂', '涓嬫媺', '鍒掕埞', 'lats', 'lat', 'pull up', 'pullup', 'pull-up', 'pulldown', 'row'],
        },
        {
          groups: ['traps'],
          terms: ['鏂滄柟鑲?, '涓婅儗', '鑰歌偐', 'traps', 'trapezius', 'shrug'],
        },
        {
          groups: ['erectors'],
          terms: ['绔栬剨鑲?, '涓嬭儗', '鑵拌儗', 'erector', 'lower back', 'back extension'],
        },
        {
          groups: ['front-delts', 'side-delts', 'rear-delts'],
          terms: ['鑲?, '鑲╅儴', '涓夎鑲?, 'shoulder', 'shoulders', 'delts', 'deltoids'],
        },
        {
          groups: ['front-delts'],
          terms: ['鑲╁墠鏉?, '鍓嶆潫', '鍓嶈偐', 'front delts', 'frontdelts', 'front deltoid', 'anterior deltoid', 'front raise'],
        },
        {
          groups: ['side-delts'],
          terms: ['鑲╀腑鏉?, '涓潫', '渚ц偐', 'side delts', 'sidedelts', 'lateral deltoid', 'lateral raise', 'side raise'],
        },
        {
          groups: ['rear-delts'],
          terms: ['鑲╁悗鏉?, '鍚庢潫', '鍚庤偐', 'rear delts', 'reardelts', 'posterior deltoid', 'reverse fly', 'face pull'],
        },
        {
          groups: ['biceps'],
          terms: ['浜屽ご', '鑲变簩澶磋倢', '鎵嬭噦鍓嶄晶', '寮妇', 'biceps', 'curl'],
        },
        {
          groups: ['triceps'],
          terms: ['涓夊ご', '鑲变笁澶磋倢', '鎵嬭噦鍚庝晶', '鑷傚眻浼?, 'triceps', 'pushdown', 'skullcrusher'],
        },
        {
          groups: ['forearms-front', 'forearms-back'],
          terms: ['灏忚噦', '鍓嶈噦', '鎻″姏', '鑵?, 'forearm', 'forearms', 'wrist', 'grip'],
        },
        {
          groups: ['abs'],
          terms: ['鑵?, '鑵归儴', '鑵硅倢', '鏍稿績', '鍗疯吂', '涓捐吙', '骞虫澘鏀拺', 'abs', 'abdominals', 'core', 'crunch', 'leg raise', 'legraise', 'knee raise', 'kneeraise', 'plank'],
        },
        {
          groups: ['thighs-front', 'thighs-back', 'glutes', 'calves-front', 'calves-back'],
          terms: ['鑵?, '鑵块儴', 'legs'],
        },
        {
          groups: ['thighs-front', 'thighs-back'],
          terms: ['澶ц吙', '鑲″洓澶磋倢', '鑵樼怀鑲?, '娣辫共', '绠韫?, '鑵夸妇', '鑵垮集涓?, 'thigh', 'thighs', 'quadriceps', 'quads', 'hamstrings', 'squat', 'lunge', 'leg press', 'legpress', 'leg curl', 'legcurl'],
        },
        {
          groups: ['glutes'],
          terms: ['鑷€', '鑷€閮?, '鑷€澶ц倢', '鑷€妗?, 'glutes', 'gluteus', 'hip thrust', 'hipthrust', 'bridge'],
        },
        {
          groups: ['calves-front', 'calves-back'],
          terms: ['灏忚吙', '鎻愯傅', 'calf', 'calves', 'calf raise', 'calfraise'],
        },
      ]
      */

      rules.forEach(({ groups, terms }) => {
        const matched = terms.some((term) => {
          const normalized = term.toLowerCase()
          const normalizedCompact = normalized.replace(/\s+/g, '')
          if (raw === normalized || compact === normalizedCompact) return true
          const isChineseTerm = /[\u4e00-\u9fa5]/.test(normalized)
          if (isChineseTerm && normalized.length <= 1) return false
          const broadEnglishTerms = new Set(['back', 'legs', 'leg', 'shoulder', 'shoulders', 'delts', 'deltoids'])
          if (broadEnglishTerms.has(normalizedCompact)) return false
          return raw.includes(normalized) || compact.includes(normalizedCompact)
        })
        if (matched) groups.forEach((group) => matchedGroups.add(group))
      })

      return [...matchedGroups]
    },
    exerciseSearchText(exercise) {
      const groupIds = this.getExerciseFineGroups(exercise)
      const groupLabels = groupIds.flatMap((id) => [
        id,
        FILTER_BY_ID[id]?.label,
        MUSCLE_LABELS.zh[id],
        MUSCLE_LABELS.en[id],
        MUSCLE_LABELS.ko[id],
      ])
      const category = this.normalizeCategory(exercise.category)
      const primaryMuscles = this.extractMuscleLine(exercise.key_points, 'Primary muscles')
      const categoryWords = {
        chest: 'chest 胸 胸部 胸肌 가슴',
        back: 'back 背 背部 背阔肌 등 광배근',
        shoulders: 'shoulders shoulder 肩 肩部 三角肌 어깨 삼각근',
        abs: 'abs abdominals core 腹 腹部 腹肌 核心 복근 코어',
        legs: 'legs thighs glutes 腿 腿部 大腿 臀 臀部 하체 허벅지 둔근',
        arms: 'arms biceps triceps forearms 手臂 二头 三头 小臂 팔 이두근 삼두근 전완근',
      }

      return [
        exercise.name,
        this.localizedExerciseName(exercise, 'zh'),
        this.localizedExerciseName(exercise, 'ko'),
        exercise.category,
        category,
        categoryWords[category],
        ...primaryMuscles,
        ...groupLabels,
      ]
        .filter(Boolean)
        .join(' ')
        .toLowerCase()
    },
    exerciseText(exercise) {
      return `${exercise.name || ''} ${this.localizedExerciseName(exercise, 'zh')} ${this.localizedExerciseName(exercise, 'ko')} ${this.localizedExerciseDescription(exercise)} ${this.localizedExerciseKeyPoints(exercise)}`.toLowerCase()
    },
    exerciseContentKey(exercise) {
      return String(exercise?.name || '').trim().toLowerCase()
    },
    localizedExerciseContent(exercise) {
      const item = EXERCISE_CONTENT_TRANSLATIONS[this.exerciseContentKey(exercise)]
      return item?.[this.currentLanguage] || item?.en || null
    },
    localizedExerciseName(exercise, languageId = this.currentLanguage) {
      const rawName = String(exercise?.name || '').trim()
      if (!rawName || languageId === 'en') return rawName
      const key = this.exerciseContentKey(exercise)
      const exact = EXERCISE_NAME_TRANSLATIONS[languageId]?.[key]
      if (exact) return exact
      const replacements = EXERCISE_NAME_REPLACEMENTS[languageId] || []
      const replaced = applyLanguageReplacements(rawName, replacements)
        .replace(/\s*-\s*/g, ' - ')
        .replace(/\s+/g, ' ')
        .trim()
      return this.hasUntranslatedEnglish(replaced) ? this.generatedLocalizedExerciseName(exercise, languageId) : replaced
    },
    genericLocalizedExerciseText(text, languageId = this.currentLanguage) {
      const rawText = String(text || '')
      if (!rawText || languageId === 'en') return rawText
      return applyLanguageReplacements(rawText, EXERCISE_TEXT_REPLACEMENTS[languageId] || [])
        .replace(/\s+([,.])/g, '$1')
        .replace(/(\d+)\.\s*/g, '$1.')
        .trim()
    },
    hasUntranslatedEnglish(text) {
      return /[A-Za-z]/.test(String(text || ''))
    },
    filterLabelForLanguage(filterId, languageId = this.currentLanguage) {
      return MUSCLE_LABELS[languageId]?.[filterId] || MUSCLE_LABELS.zh[filterId] || FILTER_BY_ID[filterId]?.label || filterId
    },
    localizedStructuredValues(exercise, label, languageId = this.currentLanguage) {
      const values = this.extractMuscleLine(exercise?.key_points, label)
      const maps = {
        zh: {
          abdominals: '腹肌',
          abductors: '外展肌',
          adductors: '内收肌',
          biceps: '肱二头肌',
          calves: '小腿',
          chest: '胸部',
          forearms: '前臂',
          glutes: '臀部',
          hamstrings: '腘绳肌',
          lats: '背阔肌',
          'lower back': '下背部',
          'middle back': '中背部',
          quadriceps: '大腿',
          shoulders: '肩部',
          traps: '斜方肌',
          triceps: '肱三头肌',
          'body only': '徒手',
          barbell: '杠铃',
          dumbbell: '哑铃',
          cable: '绳索',
          machine: '器械',
          bands: '弹力带',
          kettlebell: '壶铃',
          'medicine ball': '药球',
          'exercise ball': '健身球',
          foam: '泡沫轴',
          other: '',
          unknown: '',
        },
        ko: {
          abdominals: '복근',
          abductors: '외전근',
          adductors: '내전근',
          biceps: '이두근',
          calves: '종아리',
          chest: '가슴',
          forearms: '전완근',
          glutes: '둔근',
          hamstrings: '햄스트링',
          lats: '광배근',
          'lower back': '허리',
          'middle back': '중부 등',
          quadriceps: '허벅지',
          shoulders: '어깨',
          traps: '승모근',
          triceps: '삼두근',
          'body only': '맨몸',
          barbell: '바벨',
          dumbbell: '덤벨',
          cable: '케이블',
          machine: '머신',
          bands: '밴드',
          kettlebell: '케틀벨',
          'medicine ball': '메디신볼',
          'exercise ball': '짐볼',
          foam: '폼롤러',
          other: '',
          unknown: '',
        },
      }
      return values.map((value) => maps[languageId]?.[value] || value).filter(Boolean)
    },
    inferredExerciseAction(name, languageId = this.currentLanguage) {
      const value = String(name || '').toLowerCase()
      const actions = [
        [/stretch|smr|pose/, { zh: '拉伸', ko: '스트레칭' }],
        [/bench press|chest press|press/, { zh: '推举', ko: '프레스' }],
        [/fly|flye/, { zh: '飞鸟', ko: '플라이' }],
        [/pull-up|pull up|pull ups|chin-up/, { zh: '引体向上', ko: '풀업' }],
        [/pulldown/, { zh: '下拉', ko: '풀다운' }],
        [/row/, { zh: '划船', ko: '로우' }],
        [/curl/, { zh: '弯举', ko: '컬' }],
        [/extension/, { zh: '伸展', ko: '익스텐션' }],
        [/raise/, { zh: '平举', ko: '레이즈' }],
        [/crunch/, { zh: '卷腹', ko: '크런치' }],
        [/knee raise|leg raise|hip raise/, { zh: '举腿', ko: '레그 레이즈' }],
        [/squat/, { zh: '深蹲', ko: '스쿼트' }],
        [/lunge|split squat/, { zh: '箭步蹲', ko: '런지' }],
        [/deadlift/, { zh: '硬拉', ko: '데드리프트' }],
        [/bridge|hip thrust/, { zh: '臀桥', ko: '힙 브리지' }],
        [/calf/, { zh: '提踵', ko: '카프 레이즈' }],
        [/shrug/, { zh: '耸肩', ko: '슈러그' }],
        [/walk|carry|drag/, { zh: '行走训练', ko: '워크' }],
      ]
      const match = actions.find(([pattern]) => pattern.test(value))
      return match ? match[1][languageId] : languageId === 'ko' ? '운동' : '训练动作'
    },
    generatedLocalizedExerciseName(exercise, languageId = this.currentLanguage) {
      const groups = this.getExerciseFineGroups(exercise)
      const focus = groups[0] ? this.filterLabelForLanguage(groups[0], languageId) : ''
      const equipment = this.localizedStructuredValues(exercise, 'Equipment', languageId)[0] || ''
      const action = this.inferredExerciseAction(exercise?.name, languageId)
      const parts = [equipment, focus, action].filter(Boolean)
      if (!parts.length) return languageId === 'ko' ? '운동' : '训练动作'
      return languageId === 'ko' ? parts.join(' ') : parts.join('')
    },
    generatedLocalizedExerciseDescription(exercise, languageId = this.currentLanguage) {
      const name = this.generatedLocalizedExerciseName(exercise, languageId)
      const muscles = this.localizedStructuredValues(exercise, 'Primary muscles', languageId)
      const equipment = this.localizedStructuredValues(exercise, 'Equipment', languageId)[0]
      const focus = muscles.length ? muscles.join(languageId === 'ko' ? ', ' : '、') : this.filterLabelForLanguage(this.getExerciseFineGroups(exercise)[0], languageId)
      const tool = equipment || (languageId === 'ko' ? '필요한 장비' : '所需器械')
      const templates = {
        zh: [
          `准备 ${tool}，进入 ${name} 的起始姿势，并确认主要目标是 ${focus}。`,
          '保持核心收紧、关节稳定，先用较轻重量熟悉动作轨迹。',
          `按动作名称对应的轨迹完成发力阶段，集中感受 ${focus} 主动收缩。`,
          '缓慢回到起始位置，避免借助惯性、耸肩或身体摆动代偿。',
          '按计划次数重复；如果出现疼痛、失控或明显不适，请立即停止。',
        ],
        ko: [
          `${tool}을 준비하고 ${name}의 시작 자세를 잡습니다. 주요 목표 근육은 ${focus}입니다.`,
          '코어를 고정하고 관절을 안정적으로 유지하며, 먼저 가벼운 중량으로 동작 경로를 확인합니다.',
          `${focus}이 주도적으로 수축하는 느낌에 집중하며 동작 이름에 맞는 경로로 힘을 냅니다.`,
          '반동, 어깨 들림, 몸통 흔들림 없이 천천히 시작 자세로 돌아옵니다.',
          '계획된 반복 횟수만큼 수행하고 통증이나 자세 붕괴가 느껴지면 즉시 중단합니다.',
        ],
      }
      return templates[languageId].map((step, index) => `${index + 1}.${step}`).join('\n\n')
    },
    localizedExerciseDescription(exercise) {
      const translated = EXERCISE_DESCRIPTION_TRANSLATIONS[this.currentLanguage]?.[this.exerciseContentKey(exercise)]
      if (translated?.length) return translated.map((step, index) => `${index + 1}.${step}`).join('\n\n')
      const contentDescription = this.localizedExerciseContent(exercise)?.description
      if (contentDescription) return contentDescription
      const generic = this.genericLocalizedExerciseText(exercise?.description || '')
      if (this.currentLanguage === 'en' || (generic && !this.hasUntranslatedEnglish(generic))) return generic
      return this.generatedLocalizedExerciseDescription(exercise, this.currentLanguage)
    },
    localizedExerciseKeyPoints(exercise) {
      return this.localizedExerciseContent(exercise)?.key_points || this.localizeStructuredKeyPoints(exercise?.key_points || '')
    },
    localizeStructuredKeyPoints(text) {
      const rawText = String(text || '')
      if (this.currentLanguage === 'en' || !rawText) return rawText
      const labels = {
        zh: {
          'Primary muscles': '主要肌群',
          'Secondary muscles': '辅助肌群',
          Equipment: '器械',
          Level: '难度',
          Mechanic: '动作类型',
        },
        ko: {
          'Primary muscles': '주요 근육',
          'Secondary muscles': '보조 근육',
          Equipment: '장비',
          Level: '난이도',
          Mechanic: '동작 유형',
        },
      }
      const valueMaps = {
        zh: {
          abdominals: '腹肌',
          abductors: '外展肌',
          adductors: '内收肌',
          biceps: '肱二头肌',
          calves: '小腿',
          chest: '胸部',
          forearms: '前臂',
          glutes: '臀部',
          hamstrings: '腘绳肌',
          lats: '背阔肌',
          'lower back': '下背部',
          'middle back': '中背部',
          neck: '颈部',
          quadriceps: '股四头肌',
          shoulders: '肩部',
          traps: '斜方肌',
          triceps: '肱三头肌',
          none: '无',
          'body only': '徒手',
          barbell: '杠铃',
          dumbbell: '哑铃',
          cable: '绳索',
          machine: '器械',
          bands: '弹力带',
          beginner: '初级',
          intermediate: '中级',
          expert: '高级',
          compound: '复合动作',
          isolation: '孤立动作',
          unknown: '未知',
        },
        ko: {
          abdominals: '복근',
          abductors: '외전근',
          adductors: '내전근',
          biceps: '이두근',
          calves: '종아리',
          chest: '가슴',
          forearms: '전완근',
          glutes: '둔근',
          hamstrings: '햄스트링',
          lats: '광배근',
          'lower back': '허리',
          'middle back': '중부 등',
          neck: '목',
          quadriceps: '대퇴사두근',
          shoulders: '어깨',
          traps: '승모근',
          triceps: '삼두근',
          none: '없음',
          'body only': '맨몸',
          barbell: '바벨',
          dumbbell: '덤벨',
          cable: '케이블',
          machine: '머신',
          bands: '밴드',
          beginner: '초급',
          intermediate: '중급',
          expert: '고급',
          compound: '복합 동작',
          isolation: '고립 동작',
          unknown: '알 수 없음',
        },
      }
      const safetyTip = {
        zh: 'Keep the movement controlled and stop if pain appears.',
        ko: 'Keep the movement controlled and stop if pain appears.',
      }
      const safetyTranslation = {
        zh: '保持动作受控；如果出现疼痛，请立即停止。',
        ko: '동작을 통제하며 수행하고 통증이 나타나면 즉시 중단하세요.',
      }

      return rawText
        .split(/\r?\n/)
        .map((line) => {
          const trimmed = line.trim()
          if (!trimmed) return ''
          if (trimmed === safetyTip[this.currentLanguage]) return safetyTranslation[this.currentLanguage]
          const match = trimmed.match(/^([^:]+):\s*(.*)$/)
          if (!match) return trimmed
          const label = labels[this.currentLanguage][match[1]] || match[1]
          const values = match[2]
            .split(',')
            .map((value) => {
              const compact = value.trim().toLowerCase()
              return valueMaps[this.currentLanguage][compact] || value.trim()
            })
            .join('、')
          return `${label}: ${values}`
        })
        .filter(Boolean)
        .join('\n')
    },
    normalizeCategory(value) {
      const key = String(value || '').toLowerCase().trim()
      const aliases = {
        chest: 'chest',
        back: 'back',
        shoulders: 'shoulders',
        abs: 'abs',
        legs: 'legs',
        arms: 'arms',
        '胸部': 'chest',
        '背部': 'back',
        '肩部': 'shoulders',
        '腹部': 'abs',
        '腿部': 'legs',
        '手臂': 'arms',
      }
      return aliases[key] || key
    },
    primaryGroup(exercise) {
      return FILTER_BY_ID[this.getExerciseFineGroups(exercise)[0]] || {
        label: this.t('action'),
        color: '#475569',
      }
    },
    primaryGroupLabel(exercise) {
      const groupId = this.getExerciseFineGroups(exercise)[0]
      return groupId ? this.filterLabel(groupId) : this.primaryGroup(exercise).label
    },
    primaryGroupColor(exercise) {
      return this.primaryGroup(exercise).color
    },
    countByFilter(filterId) {
      return this.exercises.filter((exercise) => this.getExerciseFineGroups(exercise).includes(filterId)).length
    },
    fixUrl(url) {
      if (!url) return ''
      const value = String(url)
      if (value.startsWith('http')) return value
      if (value.startsWith('/media/')) return `${API_BASE}${value}`
      const cleanPath = value.replace(/^\/+/, '')
      return cleanPath.startsWith('media/') ? `${API_BASE}/${cleanPath}` : `${API_BASE}/media/${cleanPath}`
    },
    firstInstruction(exercise) {
      const text = this.localizedExerciseDescription(exercise) || this.localizedExerciseKeyPoints(exercise) || ''
      return this.splitText(text)[0] || this.t('noExerciseText')
    },
    splitText(text) {
      return String(text || '')
        .split(/\r?\n+/)
        .map((item) => item.replace(/^\d+\.\s*/, '').trim())
        .filter(Boolean)
    },
    playPreview(event) {
      const video = event.currentTarget.querySelector('video')
      if (video) video.play().catch(() => {})
    },
    pausePreview(event) {
      const video = event.currentTarget.querySelector('video')
      if (video) {
        video.pause()
        video.currentTime = 0
      }
    },
    openDetail(exercise) {
      this.selectedExercise = exercise
      const record = this.wrongBookRaw.find((item) => item.exercise_id === exercise.id)
      this.wrongBookNote = record ? record.user_note : ''
      this.wrongBookReason = record ? record.error_category : 'form'
      this.wrongBookStatus = record ? record.mastery_status : 'unfixed'
      this.resetSelfCheck()
      this.syncSelfCheckNoteLanguage()
      window.scrollTo({ top: 0, behavior: 'smooth' })
    },
    closeDetail() {
      this.selectedExercise = null
      this.wrongBookNote = ''
      this.wrongBookReason = 'form'
      this.wrongBookStatus = 'unfixed'
      this.resetSelfCheck()
    },
    isInWrongBook(exerciseId) {
      return this.wrongBookIds.includes(exerciseId)
    },
    async toggleWrongBook(exercise) {
      try {
        const wasInBook = this.isInWrongBook(exercise.id)
        const res = await axios.post(`${API_BASE}/api/wrong-book/toggle/`, {
          exercise_id: exercise.id,
          user_note: this.wrongBookNote,
          error_category: this.wrongBookReason,
          mastery_status: this.wrongBookStatus,
        })

        if (res.data && res.data.code === 200) {
          await this.fetchWrongBookList()
          this.showToast(wasInBook ? this.t('removedWrongBook') : this.t('addedWrongBook'))
          if (!wasInBook) {
            const record = this.wrongBookRaw.find((item) => item.exercise_id === exercise.id)
            this.wrongBookNote = record ? record.user_note : this.wrongBookNote
            this.wrongBookReason = record ? record.error_category : this.wrongBookReason
            this.wrongBookStatus = record ? record.mastery_status : this.wrongBookStatus
          }
          return
        }

        this.showToast((res.data && res.data.message) || this.t('actionFailed'))
      } catch (error) {
        this.showToast(this.t('backendFailed'))
      }
    },
    async updateWrongBookRecord(exercise) {
      try {
        const res = await axios.post(`${API_BASE}/api/wrong-book/update/`, {
          exercise_id: exercise.id,
          user_note: this.wrongBookNote,
          error_category: this.wrongBookReason,
          mastery_status: this.wrongBookStatus,
        })
        if (res.data?.code === 200) {
          await this.fetchWrongBookList()
          this.showToast(this.t('wrongBookSaved'))
          return
        }
        this.showToast((res.data && res.data.message) || this.t('actionFailed'))
      } catch (error) {
        this.showToast(this.t('backendFailed'))
      }
    },
    async reviewWrongBook(exercise, outcome) {
      try {
        const res = await axios.post(`${API_BASE}/api/wrong-book/review/`, {
          exercise_id: exercise.id,
          outcome,
        })
        if (res.data?.code === 200) {
          await this.fetchWrongBookList()
          this.showToast(outcome === 'fixed' ? this.t('reviewFixedSaved') : this.t('reviewWrongSaved'))
          return
        }
        this.showToast((res.data && res.data.message) || this.t('actionFailed'))
      } catch (error) {
        this.showToast(this.t('backendFailed'))
      }
    },
    showToast(message) {
      this.toastMessage = message
      window.clearTimeout(this.toastTimer)
      this.toastTimer = window.setTimeout(() => {
        this.toastMessage = ''
      }, 2200)
    },
  },
}
</script>

<style>
:root {
  --surface: #ffffff;
  --surface-soft: #f7f9fb;
  --page-bg: #edf2f5;
  --blue: #24439b;
  --blue-dark: #172d76;
  --text-strong: #0f172a;
  --text-soft: #64748b;
  --line: #d7e0e8;
  --shadow: 0 16px 34px rgba(15, 23, 42, 0.11);
}

body {
  margin: 0;
  color: var(--text-strong);
  background: var(--page-bg);
  font-family:
    Inter,
    "PingFang SC",
    "Microsoft YaHei",
    Arial,
    sans-serif;
}

button,
input,
textarea {
  font: inherit;
}

button {
  cursor: pointer;
}

.gym-shell {
  min-height: 100vh;
}

.app-header {
  position: sticky;
  top: 0;
  z-index: 20;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding: 16px clamp(18px, 4vw, 42px);
  border-bottom: 1px solid rgba(148, 163, 184, 0.24);
  background: rgba(255, 255, 255, 0.94);
  backdrop-filter: blur(14px);
}

.section-label {
  display: block;
  color: var(--text-soft);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.brand-mark h1,
.rail-toolbar h2,
.library-titlebar h2 {
  margin: 2px 0 0;
  letter-spacing: 0;
}

.brand-mark h1 {
  font-size: 24px;
  font-weight: 900;
}

.main-nav {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--surface);
}

.main-nav button {
  min-height: 34px;
  border: 0;
  border-radius: 6px;
  background: transparent;
  color: #334155;
  padding: 0 14px;
  font-weight: 900;
  white-space: nowrap;
  word-break: keep-all;
}

.main-nav button.active {
  background: var(--blue);
  color: white;
}

.header-tools {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.search-box {
  display: grid;
  grid-template-columns: auto minmax(180px, 280px);
  align-items: center;
  gap: 10px;
  height: 42px;
  padding: 0 12px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--surface);
}

.search-box span {
  color: var(--blue);
  font-size: 13px;
  font-weight: 850;
}

.search-box input {
  width: 100%;
  border: 0;
  outline: 0;
  color: var(--text-strong);
  background: transparent;
}

.language-picker {
  position: relative;
}

.language-trigger {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  height: 42px;
  min-width: 88px;
  padding: 0 12px;
  border: 1px solid #b8c7e6;
  border-radius: 8px;
  background: var(--surface);
  color: var(--blue);
  font-weight: 900;
}

.language-trigger .chevron {
  color: #64748b;
  font-size: 14px;
}

.flag-image {
  display: block;
  width: 22px;
  height: 15px;
  flex: none;
  border: 1px solid rgba(15, 23, 42, 0.16);
  border-radius: 2px;
  object-fit: cover;
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.08);
}

.language-menu {
  position: absolute;
  top: calc(100% + 8px);
  right: 0;
  z-index: 40;
  display: grid;
  min-width: 220px;
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: white;
  box-shadow: 0 18px 42px rgba(15, 23, 42, 0.18);
}

.language-menu button {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 46px;
  border: 0;
  border-radius: 0;
  background: white;
  color: #334155;
  padding: 0 16px;
  text-align: left;
  font-weight: 750;
}

.language-menu button:hover,
.language-menu button.active {
  background: #f1f5f9;
  color: var(--blue);
}

.workspace,
.detail-workspace {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(330px, 420px);
  gap: 24px;
  width: min(1600px, calc(100% - 36px));
  margin: 24px auto 48px;
}

.library-panel,
.exercise-detail,
.right-rail {
  min-width: 0;
  border: 1px solid rgba(148, 163, 184, 0.28);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: var(--shadow);
}

.library-panel {
  padding: 18px;
}

.library-titlebar,
.rail-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.library-titlebar {
  padding-bottom: 16px;
}

.library-titlebar h2,
.rail-toolbar h2 {
  font-size: 26px;
  font-weight: 900;
}

.wrongbook-toggle,
.ghost-action,
.back-action,
.wrongbook-action {
  min-height: 38px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--surface);
  color: var(--text-strong);
  font-weight: 850;
}

.ghost-action,
.back-action {
  padding: 0 14px;
}

.wrongbook-toggle,
.wrongbook-action {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 0 14px;
}

.wrongbook-toggle strong {
  min-width: 20px;
  padding: 1px 7px;
  border-radius: 999px;
  background: #fee2e2;
  color: #be123c;
  font-size: 12px;
}

.wrongbook-toggle.active {
  border-color: #dc2626;
  background: #fff1f2;
  color: #be123c;
}

.result-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  min-height: 34px;
  margin-bottom: 12px;
  color: var(--text-soft);
  font-size: 13px;
  font-weight: 800;
}

.exercise-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 14px;
}

.exercise-card {
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--surface);
  outline: none;
  transition:
    border-color 0.18s ease,
    box-shadow 0.18s ease,
    transform 0.18s ease;
}

.exercise-card:hover,
.exercise-card:focus {
  border-color: #8fa3c8;
  box-shadow: 0 16px 30px rgba(15, 23, 42, 0.13);
  transform: translateY(-2px);
}

.exercise-media {
  position: relative;
  height: 178px;
  overflow: hidden;
  background: #111827;
}

.exercise-media video,
.exercise-media img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.media-placeholder {
  display: grid;
  height: 100%;
  place-items: center;
  color: #cbd5e1;
  font-weight: 850;
}

.media-placeholder.large {
  min-height: 460px;
}

.category-pill,
.level-pill {
  display: inline-flex;
  align-items: center;
  min-height: 26px;
  padding: 0 10px;
  border-radius: 999px;
  background: color-mix(in srgb, var(--pill-color, #1d4ed8) 16%, white);
  color: var(--pill-color, #1d4ed8);
  font-size: 12px;
  font-weight: 900;
}

.category-pill {
  position: absolute;
  top: 10px;
  left: 10px;
}

.exercise-copy {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  min-height: 126px;
  padding: 14px;
}

.exercise-copy h3 {
  margin: 0 0 8px;
  font-size: 18px;
  font-weight: 900;
  line-height: 1.25;
}

.exercise-copy p {
  display: -webkit-box;
  margin: 0;
  overflow: hidden;
  color: var(--text-soft);
  font-size: 14px;
  line-height: 1.55;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
}

.detail-link {
  align-self: flex-end;
  color: var(--blue);
  font-size: 13px;
  font-weight: 900;
  white-space: nowrap;
}

.right-rail {
  position: sticky;
  top: 92px;
  align-self: start;
  max-height: calc(100vh - 116px);
  overflow: auto;
}

.rail-toolbar {
  padding: 18px 18px 14px;
  background: var(--blue);
  color: white;
}

.rail-toolbar .section-label {
  color: rgba(255, 255, 255, 0.72);
}

.rail-toolbar .ghost-action {
  border-color: rgba(255, 255, 255, 0.32);
  background: rgba(255, 255, 255, 0.1);
  color: white;
}

.map-stage {
  margin: 0;
  border-bottom: 1px solid var(--line);
  background: #f8fafc;
}

.map-stage.compact {
  min-height: 360px;
}

.interactive-body-map {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
  min-height: 430px;
  padding: 20px 14px 16px;
}

.compact .interactive-body-map {
  min-height: 340px;
}

.body-map-view {
  position: relative;
  display: grid;
  min-width: 0;
  place-items: center;
}

.body-map-label {
  position: absolute;
  top: 0;
  left: 50%;
  z-index: 2;
  transform: translateX(-50%);
  color: #64748b;
  font-size: 10px;
  font-weight: 900;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.body-chart-host {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 390px;
}

.compact .body-chart-host {
  min-height: 310px;
}

.body-chart-host .body-chart-container {
  padding: 18px 0 0 !important;
}

.body-chart-host .body-chart-svg {
  width: 100% !important;
  max-width: 190px !important;
  max-height: 390px !important;
  filter: drop-shadow(0 8px 16px rgba(30, 41, 59, 0.08)) !important;
}

.compact .body-chart-host .body-chart-svg {
  max-width: 155px !important;
  max-height: 310px !important;
}

.body-chart-host .body-chart-background {
  opacity: 0 !important;
}

.body-chart-host .body-chart-muscle {
  fill: #f6f7f8 !important;
  fill-opacity: 1 !important;
  stroke: #454a68 !important;
  stroke-linecap: round !important;
  stroke-linejoin: round !important;
  stroke-width: 0.16 !important;
}

.body-chart-host .body-chart-muscle:hover {
  fill: #fee2e2 !important;
  stroke: #dc2626 !important;
}

.body-chart-host .body-chart-muscle[aria-label*='selected'] {
  fill: #ef4444 !important;
  stroke: #991b1b !important;
  stroke-width: 0.2 !important;
}

.filter-groups {
  display: grid;
  gap: 18px;
  padding: 18px;
}

.filter-groups h3 {
  margin: 0 0 10px;
  color: #334155;
  font-size: 15px;
  font-weight: 900;
}

.filter-row {
  display: grid;
  grid-template-columns: 14px 1fr auto;
  align-items: center;
  gap: 10px;
  width: 100%;
  min-height: 38px;
  margin-top: 7px;
  border: 1px solid transparent;
  border-radius: 8px;
  background: transparent;
  color: #334155;
  text-align: left;
  font-weight: 850;
}

.filter-row span {
  width: 12px;
  height: 12px;
  border: 2px solid #cbd5e1;
  border-radius: 3px;
  background: white;
}

.filter-row strong {
  color: var(--text-soft);
  font-size: 12px;
}

.filter-row:hover,
.filter-row.active {
  border-color: color-mix(in srgb, var(--filter-color) 38%, white);
  background: color-mix(in srgb, var(--filter-color) 10%, white);
}

.filter-row.active span {
  border-color: var(--filter-color);
  background: var(--filter-color);
}

.empty-state {
  display: grid;
  min-height: 340px;
  place-items: center;
  align-content: center;
  gap: 8px;
  border: 1px dashed #cbd5e1;
  border-radius: 8px;
  background: #f8fafc;
  text-align: center;
}

.empty-state h3,
.empty-state p {
  margin: 0;
}

.empty-state h3 {
  font-size: 22px;
  font-weight: 900;
}

.empty-state p {
  color: var(--text-soft);
}

.correction-workspace {
  display: grid;
  gap: 18px;
  width: min(1500px, calc(100% - 36px));
  margin: 24px auto 48px;
}

.correction-hero,
.correction-panel {
  border: 1px solid rgba(148, 163, 184, 0.28);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: var(--shadow);
}

.correction-hero {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 24px;
  align-items: center;
  padding: 28px 32px;
  background:
    radial-gradient(circle at 10% 20%, rgba(36, 67, 155, 0.12), transparent 34%),
    linear-gradient(135deg, #ffffff 0%, #f7faff 100%);
}

.correction-hero h2 {
  margin: 8px 0 10px;
  font-size: clamp(32px, 5vw, 54px);
  font-weight: 950;
  line-height: 1.05;
}

.correction-hero p {
  max-width: 720px;
  margin: 0;
  color: #58708f;
  font-size: 16px;
  line-height: 1.7;
}

.correction-hero-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(116px, 1fr));
  gap: 10px;
}

.correction-hero-stats article {
  min-height: 86px;
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: white;
}

.correction-hero-stats span,
.correction-section-head small,
.correction-metrics span,
.suggestion-box span {
  color: var(--text-soft);
  font-size: 12px;
  font-weight: 850;
}

.correction-hero-stats strong {
  display: block;
  margin-top: 8px;
  color: var(--blue);
  font-size: 30px;
  font-weight: 950;
}

.correction-grid {
  display: grid;
  grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr);
  gap: 18px;
}

.correction-panel {
  min-width: 0;
  padding: 22px;
}

.correction-section-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18px;
  margin-bottom: 18px;
}

.correction-section-head h3 {
  margin: 6px 0 0;
  font-size: 24px;
  font-weight: 950;
}

.reason-chart {
  display: grid;
  gap: 14px;
}

.reason-row {
  display: grid;
  gap: 8px;
}

.reason-row-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  font-weight: 900;
}

.reason-row-head strong {
  color: var(--blue);
}

.reason-track {
  height: 10px;
  overflow: hidden;
  border-radius: 999px;
  background: #e7edf4;
}

.reason-track span {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #24439b, #16a3b8);
}

.suggestion-template-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.suggestion-template-list article {
  min-height: 128px;
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: #f8fafc;
}

.suggestion-template-list strong {
  color: var(--blue);
  font-weight: 950;
}

.suggestion-template-list p,
.suggestion-box p {
  margin: 8px 0 0;
  color: #475569;
  line-height: 1.65;
}

.correction-list-panel .ghost-action {
  min-width: 120px;
}

.correction-card-list {
  display: grid;
  gap: 14px;
}

.correction-card {
  display: grid;
  grid-template-columns: 154px minmax(0, 1fr) auto;
  gap: 18px;
  align-items: center;
  padding: 16px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: #fbfdff;
}

.correction-card-media {
  height: 104px;
  overflow: hidden;
  border-radius: 8px;
  background: #0f172a;
}

.correction-card-media img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.correction-card-copy {
  min-width: 0;
}

.correction-card-copy h3 {
  margin: 8px 0 6px;
  font-size: 22px;
  font-weight: 950;
  line-height: 1.2;
}

.correction-card-copy > p {
  display: -webkit-box;
  margin: 0;
  overflow: hidden;
  color: #526881;
  line-height: 1.55;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.correction-badges,
.correction-metrics {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.correction-badges span {
  min-height: 24px;
  padding: 3px 10px;
  border-radius: 999px;
  background: #eaf1ff;
  color: var(--blue);
  font-size: 12px;
  font-weight: 950;
}

.correction-badges span:first-child {
  background: #fff1f2;
  color: #be123c;
}

.correction-metrics {
  margin-top: 10px;
}

.correction-metrics span {
  padding: 4px 8px;
  border-radius: 6px;
  background: white;
}

.correction-metrics strong {
  color: var(--blue);
}

.suggestion-box {
  margin-top: 12px;
  padding: 12px;
  border-left: 4px solid var(--blue);
  border-radius: 8px;
  background: white;
}

.exercise-detail {
  overflow: hidden;
  background: white;
}

.back-action {
  margin: 18px 18px 0;
}

.detail-titlebar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  margin: 18px 18px 0;
  padding: 18px 24px;
  border-radius: 8px 8px 0 0;
  background: var(--blue);
  color: white;
}

.detail-titlebar h2 {
  margin: 8px 0 0;
  font-size: clamp(30px, 5vw, 48px);
  font-weight: 950;
  line-height: 1.05;
}

.detail-titlebar .level-pill {
  --pill-color: #16a34a;
  background: rgba(255, 255, 255, 0.92);
}

.wrongbook-action {
  border-color: rgba(255, 255, 255, 0.28);
  background: white;
  color: var(--blue);
  white-space: nowrap;
}

.wrongbook-action.danger {
  border-color: #dc2626;
  background: #dc2626;
  color: white;
}

.detail-media-shell {
  margin: 0 18px;
  background: #101827;
}

.detail-media-shell video,
.detail-media-shell img {
  display: block;
  width: 100%;
  max-height: 620px;
  min-height: 420px;
  object-fit: contain;
  background: #101827;
}

.detail-block {
  padding: 28px clamp(22px, 4vw, 42px);
  border-top: 1px solid var(--line);
}

.detail-block h3 {
  margin: 0 0 18px;
  font-size: 22px;
  font-weight: 950;
}

.step-list,
.point-list {
  display: grid;
  gap: 18px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.step-list li {
  display: grid;
  grid-template-columns: 64px 1fr;
  gap: 20px;
  align-items: start;
}

.step-list span {
  display: grid;
  width: 58px;
  height: 58px;
  place-items: center;
  border-radius: 999px;
  background: var(--blue);
  color: white;
  font-size: 20px;
  font-weight: 900;
}

.step-list p,
.point-list li {
  margin: 0;
  color: #334155;
  font-size: 18px;
  line-height: 1.7;
}

.point-list li {
  position: relative;
  padding-left: 20px;
}

.point-list li::before {
  position: absolute;
  top: 0.8em;
  left: 0;
  width: 7px;
  height: 7px;
  border-radius: 999px;
  background: #f59e0b;
  content: "";
}

.self-check-block {
  background: #f8fbff;
}

.self-check-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18px;
  margin-bottom: 18px;
}

.self-check-head h3 {
  margin-bottom: 8px;
}

.self-check-head p {
  max-width: 720px;
  margin: 0;
  color: #526881;
  line-height: 1.65;
}

.self-check-list {
  display: grid;
  gap: 12px;
}

.self-check-list article {
  display: grid;
  grid-template-columns: 44px minmax(0, 1fr) auto;
  gap: 14px;
  align-items: center;
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: white;
}

.self-check-index {
  display: grid;
  width: 36px;
  height: 36px;
  place-items: center;
  border-radius: 999px;
  background: #eaf1ff;
  color: var(--blue);
  font-weight: 950;
}

.self-check-list p {
  margin: 0;
  color: #27364a;
  font-weight: 850;
  line-height: 1.5;
}

.self-check-actions {
  display: inline-flex;
  gap: 6px;
  padding: 4px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: #f8fafc;
}

.self-check-actions button {
  min-height: 34px;
  border: 0;
  border-radius: 6px;
  background: transparent;
  color: #475569;
  padding: 0 12px;
  font-weight: 900;
  white-space: nowrap;
}

.self-check-actions button.active {
  background: var(--blue);
  color: white;
}

.self-check-result {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  margin-top: 16px;
  padding: 16px;
  border: 1px solid #bfdbfe;
  border-radius: 8px;
  background: #eff6ff;
}

.self-check-result.warning {
  border-color: #fecdd3;
  background: #fff1f2;
}

.self-check-result.success {
  border-color: #bbf7d0;
  background: #f0fdf4;
}

.self-check-result span {
  color: var(--text-soft);
  font-size: 12px;
  font-weight: 900;
}

.self-check-result strong {
  display: block;
  margin-top: 4px;
  color: var(--text-strong);
  font-size: 20px;
  font-weight: 950;
}

.self-check-result p {
  margin: 6px 0 0;
  color: #526881;
  line-height: 1.6;
}

.self-check-result button {
  min-height: 42px;
  border: 0;
  border-radius: 8px;
  background: var(--blue);
  color: white;
  padding: 0 16px;
  font-weight: 950;
  white-space: nowrap;
}

.detail-rail {
  overflow: hidden auto;
}

.detail-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 16px 18px 0;
}

.detail-tags span {
  padding: 6px 10px;
  border-radius: 999px;
  background: color-mix(in srgb, var(--tag-color) 12%, white);
  color: var(--tag-color);
  font-size: 13px;
  font-weight: 900;
}

.wrongbook-note {
  margin: 18px;
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: 8px;
  background: #f8fafc;
}

.wrongbook-controls {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
  margin-bottom: 10px;
}

.wrongbook-controls label {
  display: grid;
  gap: 6px;
  color: var(--text-soft);
  font-size: 12px;
  font-weight: 800;
}

.wrongbook-controls select,
.wrongbook-note textarea {
  width: 100%;
  box-sizing: border-box;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  padding: 10px;
  outline: 0;
  background: white;
  color: var(--text-strong);
}

.wrongbook-note textarea {
  resize: vertical;
}

.wrongbook-controls select:focus,
.wrongbook-note textarea:focus {
  border-color: var(--blue);
}

.wrongbook-stats {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 10px;
}

.wrongbook-stats span {
  border-radius: 999px;
  background: #eef2ff;
  color: var(--blue);
  padding: 4px 9px;
  font-size: 12px;
  font-weight: 850;
}

.save-wrongbook {
  width: 100%;
  min-height: 38px;
  margin-top: 10px;
  border: 0;
  border-radius: 8px;
  background: var(--blue);
  color: white;
  font-weight: 900;
}

.mistake-review {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 12px;
  padding: 10px;
  border: 1px solid #fecdd3;
  border-radius: 8px;
  background: #fff1f2;
}

.mistake-review div:first-child {
  display: grid;
  gap: 3px;
}

.mistake-review strong {
  color: #be123c;
  font-size: 13px;
}

.mistake-review span {
  color: var(--text-soft);
  font-size: 12px;
  font-weight: 750;
}

.review-actions {
  display: flex;
  gap: 8px;
}

.review-actions button {
  min-height: 32px;
  border: 1px solid #fecdd3;
  border-radius: 8px;
  background: white;
  color: #be123c;
  font-weight: 850;
  white-space: nowrap;
}

.review-actions button:first-child {
  border-color: #bbf7d0;
  color: #15803d;
}


.plan-workspace {
  padding: clamp(18px, 4vw, 42px);
}

.plan-panel {
  max-width: 1180px;
  margin: 0 auto;
}

.plan-hero {
  display: flex;
  justify-content: space-between;
  gap: 18px;
  align-items: stretch;
  padding: 26px;
  border: 1px solid rgba(148, 163, 184, 0.28);
  border-radius: 24px;
  background:
    radial-gradient(circle at 8% 0%, rgba(36, 67, 155, 0.16), transparent 35%),
    linear-gradient(135deg, #ffffff 0%, #f8fbff 100%);
  box-shadow: var(--shadow);
}

.plan-hero h2 {
  margin: 6px 0 8px;
  font-size: clamp(28px, 5vw, 48px);
  letter-spacing: -0.05em;
}

.plan-hero p {
  max-width: 680px;
  margin: 0;
  color: var(--text-soft);
  line-height: 1.7;
}

.today-card {
  min-width: 220px;
  display: grid;
  align-content: center;
  gap: 6px;
  padding: 18px;
  border-radius: 20px;
  background: #0f172a;
  color: white;
}

.today-card span,
.today-card small {
  color: rgba(255, 255, 255, 0.66);
  font-weight: 800;
}

.today-card strong {
  font-size: 22px;
}

.plan-builder {
  display: grid;
  grid-template-columns: minmax(240px, 1fr) minmax(180px, 260px) auto;
  gap: 14px;
  align-items: end;
  margin: 18px 0;
  padding: 18px;
  border: 1px solid var(--line);
  border-radius: 18px;
  background: var(--surface);
}

.plan-builder label {
  display: grid;
  gap: 8px;
  color: var(--text-soft);
  font-size: 13px;
  font-weight: 900;
}

.plan-builder select {
  min-height: 44px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: #f8fafc;
  color: var(--text-strong);
  padding: 0 12px;
  font-weight: 800;
}

.plan-builder button,
.detail-link-button {
  min-height: 44px;
  border: 0;
  border-radius: 12px;
  background: var(--blue);
  color: white;
  padding: 0 16px;
  font-weight: 900;
}

.plan-summary-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 18px;
}

.plan-summary-grid article {
  display: grid;
  gap: 6px;
  padding: 18px;
  border: 1px solid var(--line);
  border-radius: 18px;
  background: var(--surface);
}

.plan-summary-grid span,
.plan-summary-grid small {
  color: var(--text-soft);
  font-size: 12px;
  font-weight: 800;
}

.plan-summary-grid strong {
  font-size: 24px;
}

.week-strip {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 10px;
  margin-bottom: 18px;
}

.week-strip button {
  min-height: 104px;
  display: grid;
  gap: 6px;
  align-content: center;
  text-align: left;
  border: 1px solid var(--line);
  border-radius: 18px;
  background: var(--surface);
  padding: 14px;
  color: var(--text-strong);
}

.week-strip button.active {
  border-color: var(--blue);
  box-shadow: 0 14px 24px rgba(36, 67, 155, 0.16);
}

.week-strip button.rest {
  background: #f8fafc;
  color: #64748b;
}

.week-strip span,
.week-strip small {
  color: var(--text-soft);
  font-size: 12px;
  font-weight: 900;
}

.week-strip strong {
  line-height: 1.2;
}

.day-detail-card {
  padding: 22px;
  border: 1px solid var(--line);
  border-radius: 24px;
  background: var(--surface);
  box-shadow: var(--shadow);
}

.day-detail-head {
  display: flex;
  justify-content: space-between;
  gap: 18px;
  align-items: center;
  margin-bottom: 18px;
}

.day-detail-head h3 {
  margin: 4px 0 8px;
  font-size: 30px;
}

.day-detail-head p {
  margin: 0;
  color: var(--text-soft);
  line-height: 1.6;
}

.day-progress {
  width: 112px;
  height: 112px;
  flex: 0 0 auto;
  display: grid;
  place-items: center;
  align-content: center;
  border-radius: 999px;
  background: conic-gradient(var(--blue) var(--progress), #e2e8f0 0);
  position: relative;
  overflow: hidden;
}

.day-progress::after {
  content: '';
  position: absolute;
  inset: 10px;
  border-radius: inherit;
  background: white;
}

.day-progress strong,
.day-progress span {
  position: relative;
  z-index: 1;
}

.day-progress strong {
  font-size: 24px;
}

.day-progress span {
  color: var(--text-soft);
  font-size: 12px;
  font-weight: 900;
}

.rest-card {
  padding: 22px;
  border-radius: 18px;
  background: #f8fafc;
  border: 1px dashed #cbd5e1;
}

.rest-card h4,
.rest-card p {
  margin: 0;
}

.rest-card h4 {
  margin-bottom: 8px;
}

.rest-card p {
  color: var(--text-soft);
  line-height: 1.7;
}

.plan-exercise-list {
  display: grid;
  gap: 12px;
}

.plan-exercise-card {
  display: grid;
  grid-template-columns: auto 104px 1fr auto;
  gap: 14px;
  align-items: center;
  padding: 14px;
  border: 1px solid var(--line);
  border-radius: 18px;
  background: #fbfdff;
  transition: transform 0.2s ease, border-color 0.2s ease, opacity 0.2s ease;
}

.plan-exercise-card.done {
  border-color: rgba(34, 197, 94, 0.45);
  background: #f0fdf4;
}

.complete-toggle {
  width: 34px;
  height: 34px;
  border: 2px solid #cbd5e1;
  border-radius: 999px;
  background: white;
  color: #16a34a;
  font-weight: 1000;
}

.plan-exercise-card.done .complete-toggle {
  border-color: #22c55e;
  background: #dcfce7;
}

.plan-exercise-media {
  width: 104px;
  height: 78px;
  overflow: hidden;
  border-radius: 14px;
  background: #e2e8f0;
}

.plan-exercise-media img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.plan-exercise-copy span {
  color: var(--blue);
  font-size: 12px;
  font-weight: 1000;
}

.plan-exercise-copy h4 {
  margin: 4px 0;
  font-size: 18px;
}

.plan-exercise-copy p {
  margin: 0 0 8px;
  color: var(--text-soft);
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.set-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}

.set-row strong {
  color: #0f172a;
}

.set-row small {
  color: var(--text-soft);
  font-weight: 800;
}

.empty-state.compact {
  min-height: 220px;
}

.tools-workspace {
  width: min(1180px, calc(100vw - 32px));
  margin: 24px auto 48px;
}

.tools-panel {
  border: 1px solid var(--line);
  border-radius: 16px;
  background: var(--surface);
  box-shadow: var(--shadow);
  padding: 24px;
}

.tools-hero {
  display: grid;
  gap: 8px;
  margin-bottom: 18px;
}

.tools-hero h2 {
  margin: 0;
  font-size: clamp(28px, 4vw, 46px);
  font-weight: 950;
}

.tools-hero p {
  margin: 0;
  color: var(--text-soft);
  font-weight: 700;
}

.tool-tabs {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 18px;
}

.tool-tabs button {
  border: 1px solid var(--line);
  border-radius: 999px;
  background: white;
  padding: 10px 16px;
  color: #334155;
  font-weight: 900;
}

.tool-tabs button.active {
  border-color: var(--blue);
  background: var(--blue);
  color: white;
}

.tool-surface {
  border: 1px solid var(--line);
  border-radius: 14px;
  background: linear-gradient(135deg, #f8fafc, #ffffff);
  padding: 18px;
}

.tool-grid {
  display: grid;
  gap: 16px;
}

.tool-grid.two {
  grid-template-columns: minmax(0, 1.3fr) minmax(280px, 0.7fr);
}

.tool-grid.three {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.tool-card,
.result-card {
  border: 1px solid var(--line);
  border-radius: 14px;
  background: white;
  padding: 18px;
}

.tool-card h3,
.result-card h3 {
  margin: 0 0 14px;
  font-size: 18px;
  font-weight: 950;
}

.segmented-control {
  display: inline-flex;
  gap: 4px;
  padding: 4px;
  margin: 0 10px 14px 0;
  border: 1px solid var(--line);
  border-radius: 999px;
  background: #f8fafc;
}

.segmented-control button {
  border: 0;
  border-radius: 999px;
  background: transparent;
  padding: 8px 14px;
  color: #475569;
  font-weight: 950;
}

.segmented-control button.active {
  background: var(--blue);
  color: white;
}

.form-grid {
  display: grid;
  gap: 12px;
  margin-top: 12px;
}

.form-grid.two {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.form-grid.three {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.tool-card label {
  position: relative;
  display: grid;
  gap: 7px;
  color: var(--text-soft);
  font-size: 12px;
  font-weight: 900;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.tool-card input,
.tool-card select {
  width: 100%;
  min-height: 44px;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: #f8fafc;
  color: var(--text-strong);
  padding: 0 12px;
  font-size: 15px;
  font-weight: 850;
}

.tool-card em {
  position: absolute;
  right: 12px;
  bottom: 13px;
  color: #94a3b8;
  font-size: 12px;
  font-style: normal;
  font-weight: 950;
}

.result-card {
  display: grid;
  place-items: center;
  text-align: center;
  background: linear-gradient(135deg, #1d4ed8, #2563eb);
  color: white;
}

.result-card strong {
  font-size: clamp(44px, 8vw, 86px);
  line-height: 0.95;
  font-weight: 950;
}

.result-card span {
  color: #bfdbfe;
  font-weight: 900;
}

.result-card dl {
  width: 100%;
  margin: 18px 0 0;
  display: grid;
  gap: 8px;
}

.result-card dl div {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.18);
  padding-top: 8px;
}

.result-card dt,
.result-card dd {
  margin: 0;
  font-weight: 900;
}

.radio-row {
  display: flex !important;
  align-items: center;
  gap: 10px !important;
  min-height: 42px;
  padding: 8px 10px;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: #f8fafc;
  margin-bottom: 8px;
  text-transform: none !important;
  letter-spacing: 0 !important;
}

.radio-row input {
  width: 18px;
  min-height: 18px;
}

.macro-breakdown {
  display: grid;
  gap: 10px;
}

.macro-breakdown div,
.macro-result div,
.percentage-grid div {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  border: 1px solid var(--line);
  border-radius: 12px;
  background: #f8fafc;
  padding: 12px;
}

.macro-breakdown strong,
.macro-result strong,
.percentage-grid strong {
  color: var(--blue);
  font-size: 20px;
  font-weight: 950;
}

.macro-result {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin-top: 16px;
}

.macro-result div {
  display: grid;
  justify-items: center;
  text-align: center;
}

.macro-result strong {
  font-size: 38px;
}

.macro-result small {
  color: var(--text-soft);
  font-weight: 900;
}

.percentage-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 10px;
  margin-top: 16px;
}

.percentage-grid div {
  display: grid;
  justify-items: center;
  text-align: center;
}

.log-workspace {
  width: min(100% - 48px, 1500px);
  margin: 28px auto 48px;
}

.log-panel {
  display: grid;
  gap: 22px;
}

.log-hero,
.log-layout,
.progress-card {
  border: 1px solid rgba(148, 163, 184, 0.26);
  background: rgba(255, 255, 255, 0.92);
  border-radius: 30px;
  box-shadow: 0 22px 60px rgba(15, 23, 42, 0.08);
}

.log-hero {
  display: flex;
  justify-content: space-between;
  gap: 20px;
  padding: 28px;
}

.log-hero h2 {
  margin: 8px 0;
  font-size: clamp(28px, 4vw, 44px);
}

.log-hero p {
  margin: 0;
  color: var(--text-soft);
  max-width: 760px;
}

.log-hero-stats {
  display: grid;
  grid-template-columns: repeat(2, minmax(120px, 1fr));
  gap: 12px;
  min-width: 280px;
}

.log-hero-stats article,
.progress-summary {
  border-radius: 22px;
  background: linear-gradient(135deg, var(--navy), var(--blue));
  color: #fff;
  padding: 18px;
}

.log-hero-stats span,
.progress-summary span {
  display: block;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: .08em;
  opacity: .75;
}

.log-hero-stats strong,
.progress-summary strong {
  display: block;
  font-size: 34px;
  margin-top: 8px;
}

.log-layout {
  display: grid;
  grid-template-columns: minmax(320px, 0.9fr) minmax(420px, 1.1fr);
  gap: 22px;
  padding: 22px;
}

.calendar-card,
.log-detail-card {
  border-radius: 24px;
  background: #f8fafc;
  border: 1px solid var(--line);
  padding: 18px;
}

.calendar-head,
.log-detail-head,
.progress-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  margin-bottom: 16px;
}

.calendar-head button {
  border: 0;
  border-radius: 14px;
  background: #e0e7ff;
  color: var(--blue);
  width: 40px;
  height: 40px;
  font-size: 24px;
  cursor: pointer;
}

.calendar-weekdays,
.calendar-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 8px;
}

.calendar-weekdays span {
  text-align: center;
  color: var(--text-soft);
  font-size: 12px;
  font-weight: 850;
}

.calendar-grid button {
  position: relative;
  min-height: 56px;
  border: 1px solid var(--line);
  border-radius: 16px;
  background: #fff;
  color: var(--text);
  cursor: pointer;
}

.calendar-grid button.muted {
  opacity: .38;
}

.calendar-grid button.active {
  border-color: var(--blue);
  box-shadow: 0 0 0 3px rgba(37, 99, 235, .16);
}

.calendar-grid button.trained {
  background: #eff6ff;
  border-color: #93c5fd;
}

.calendar-grid strong {
  position: absolute;
  right: 7px;
  bottom: 7px;
  width: 22px;
  height: 22px;
  display: grid;
  place-items: center;
  border-radius: 999px;
  background: var(--blue);
  color: #fff;
  font-size: 12px;
}

.log-detail-head h3,
.progress-head h3 {
  margin: 6px 0 0;
  font-size: 24px;
}

.log-detail-head > strong {
  padding: 10px 14px;
  border-radius: 999px;
  background: #dcfce7;
  color: #166534;
}

.log-item-list {
  display: grid;
  gap: 12px;
}

.log-item-list article {
  display: grid;
  grid-template-columns: 86px 1fr;
  gap: 14px;
  align-items: center;
  border-radius: 20px;
  background: #fff;
  border: 1px solid var(--line);
  padding: 12px;
}

.log-item-media {
  height: 76px;
  border-radius: 16px;
  overflow: hidden;
  background: #e2e8f0;
}

.log-item-media img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.log-item-list span {
  color: var(--blue);
  font-size: 12px;
  font-weight: 850;
}

.log-item-list h4,
.log-item-list p {
  margin: 4px 0;
}

.empty-log-day {
  border: 1px dashed #cbd5e1;
  border-radius: 22px;
  padding: 28px;
  color: var(--text-soft);
  background: #fff;
}

.progress-card {
  padding: 24px;
}

.trend-chart {
  display: grid;
  grid-template-columns: repeat(28, 1fr);
  align-items: end;
  gap: 7px;
  height: 180px;
  padding: 18px;
  border-radius: 22px;
  background: #f8fafc;
  border: 1px solid var(--line);
}

.trend-chart div {
  height: 100%;
  display: flex;
  align-items: end;
}

.trend-chart span {
  display: block;
  width: 100%;
  border-radius: 999px 999px 6px 6px;
  background: linear-gradient(180deg, #60a5fa, var(--blue));
  min-height: 8px;
}

.toast {
  position: fixed;
  right: 24px;
  bottom: 24px;
  z-index: 60;
  max-width: 320px;
  padding: 12px 16px;
  border-radius: 8px;
  background: #0f172a;
  color: white;
  box-shadow: 0 18px 42px rgba(15, 23, 42, 0.24);
  font-weight: 850;
}

.toast-enter-active,
.toast-leave-active {
  transition:
    opacity 0.18s ease,
    transform 0.18s ease;
}

.toast-enter-from,
.toast-leave-to {
  opacity: 0;
  transform: translateY(10px);
}

@media (max-width: 1120px) {
  .app-header {
    flex-wrap: wrap;
    gap: 14px;
  }

  .main-nav {
    flex: 0 0 auto;
  }

  .header-tools {
    flex: 1 1 420px;
    justify-content: flex-end;
  }

  .search-box {
    grid-template-columns: auto minmax(140px, 1fr);
  }

  .workspace,
  .detail-workspace {
    grid-template-columns: 1fr;
  }

  .correction-hero,
  .correction-grid,
  .correction-card {
    grid-template-columns: 1fr;
  }

  .correction-hero-stats {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }

  .right-rail {
    position: static;
    max-height: none;
  }

  .interactive-body-map {
    min-height: 390px;
  }

  .body-chart-host {
    min-height: 350px;
  }

  .filter-groups {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .tool-grid.two,
  .tool-grid.three {
    grid-template-columns: 1fr;
  }

  .log-hero,
  .log-layout {
    grid-template-columns: 1fr;
    flex-direction: column;
  }

  .percentage-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 720px) {
  .app-header {
    position: static;
    align-items: stretch;
    flex-direction: column;
  }

  .header-tools,
  .search-box {
    width: 100%;
  }

  .search-box {
    box-sizing: border-box;
    grid-template-columns: auto 1fr;
  }

  .workspace,
  .detail-workspace,
  .tools-workspace,
  .log-workspace,
  .correction-workspace {
    width: min(100% - 24px, 1600px);
    margin-top: 12px;
  }

  .header-tools {
    flex-wrap: wrap;
  }

  .main-nav {
    width: 100%;
  }

  .main-nav button {
    flex: 1;
  }

  .tools-panel,
  .tool-surface,
  .log-hero,
  .log-layout,
  .progress-card,
  .correction-hero,
  .correction-panel {
    padding: 14px;
  }

  .log-hero-stats,
  .correction-hero-stats,
  .suggestion-template-list {
    grid-template-columns: 1fr;
    min-width: 0;
  }

  .correction-section-head,
  .correction-card {
    align-items: stretch;
    flex-direction: column;
  }

  .correction-card-media {
    width: 100%;
    height: 170px;
  }

  .calendar-grid button {
    min-height: 46px;
  }

  .form-grid.two,
  .form-grid.three,
  .macro-result,
  .percentage-grid {
    grid-template-columns: 1fr;
  }

  .filter-groups {
    grid-template-columns: 1fr;
  }

  .exercise-list {
    grid-template-columns: 1fr;
  }

  .detail-titlebar {
    align-items: flex-start;
    flex-direction: column;
    padding: 18px;
  }

  .self-check-head,
  .self-check-result {
    align-items: stretch;
    flex-direction: column;
  }

  .self-check-list article {
    grid-template-columns: 38px 1fr;
  }

  .self-check-actions {
    grid-column: 1 / -1;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
  }

  .detail-media-shell video,
  .detail-media-shell img {
    min-height: 280px;
  }

  .step-list li {
    grid-template-columns: 48px 1fr;
    gap: 14px;
  }

  .step-list span {
    width: 44px;
    height: 44px;
    font-size: 16px;
  }

  .step-list p,
  .point-list li {
    font-size: 16px;
  }
}
</style>

