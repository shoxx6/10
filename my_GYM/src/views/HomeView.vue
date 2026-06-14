<template>
  <div class="home">
    <div class="header">
      <h1>AI 健身标准动作库</h1>
      <p>点击下方部位快速筛选，点击卡片查看教学</p>
    </div>
    
    <div class="filter-group">
      <button v-for="cat in categories" :key="cat.id" 
        @click="currentCategory = cat.id"
        :class="{ 'btn-active': currentCategory === cat.id }" class="nav-btn">
        {{ cat.name }}
      </button>
    </div>

    <div class="exercise-grid">
      <div v-for="exercise in filteredExercises" :key="exercise.id" 
           class="action-card" @click="openDetail(exercise)">
        <div class="video-preview">
          <video :src="'http://127.0.0.1:8000/media/' + exercise.video" muted loop onmouseover="this.play()" onmouseout="this.pause()"></video>
          <div class="hover-label">点击查看详情</div>
        </div>
        <div class="action-info">
          <h3>{{ exercise.name }}</h3>
          <span class="level-badge">{{ exercise.level }}</span>
        </div>
      </div>
    </div>

    <transition name="fade">
      <div v-if="selectedExercise" class="wiki-modal" @click.self="closeDetail">
        <div class="modal-inner">
          <button class="modal-close" @click="closeDetail">×</button>
          
          <div class="modal-layout">
            <div class="main-video">
              <video :src="'http://127.0.0.1:8000/media/' + selectedExercise.video" 
                     controls autoplay loop></video>
            </div>
            
            <div class="main-content">
              <h2>{{ selectedExercise.name }}</h2>
              <div class="meta">
                <span>部位：{{ selectedExercise.category }}</span>
                <span>难度：{{ selectedExercise.level }}</span>
              </div>
              <div class="instruction-box">
                <h4>🎯 训练步骤与要点</h4>
                <div class="steps-text">{{ selectedExercise.key_points || '正在加载详细教学步骤...' }}</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </transition>

    <div v-if="filteredExercises.length === 0" class="empty">加载中或暂无动作...</div>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  data() {
    return {
      exercises: [],
      currentCategory: 'all',
      selectedExercise: null, // 这个变量控制弹窗的开关
      categories: [
        { id: 'all', name: '全部' }, { id: '胸部', name: '胸部' },
        { id: '肩部', name: '肩部' }, { id: '背部', name: '背部' },
        { id: '腿部', name: '腿部' }, { id: '腹部', name: '腹部' }
      ]
    }
  },
  computed: {
    filteredExercises() {
      if (this.currentCategory === 'all') return this.exercises;
      return this.exercises.filter(ex => ex.category && ex.category.includes(this.currentCategory));
    }
  },
  methods: {
    // 点击卡片触发
    openDetail(item) {
      console.log("点击了动作：", item.name); // 调试用
      this.selectedExercise = item;
      document.body.style.overflow = 'hidden'; // 弹窗时锁定背景滚动
    },
    // 关闭弹窗
    closeDetail() {
      this.selectedExercise = null;
      document.body.style.overflow = 'auto'; // 恢复滚动
    }
  },
  async mounted() {
    try {
      const res = await axios.get('http://127.0.0.1:8000/api/exercises/');
      this.exercises = res.data;
    } catch (e) {
      alert("无法获取数据，请确保后端服务已启动！");
    }
  }
}
</script>

<style scoped>
/* 核心布局 */
.home { padding: 40px; background: #ffffff; min-height: 100vh; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto; }
.header { text-align: center; margin-bottom: 40px; }

/* 导航按钮 */
.filter-group { display: flex; justify-content: center; gap: 15px; margin-bottom: 40px; }
.nav-btn { padding: 10px 24px; border: 2px solid #eee; background: white; border-radius: 8px; cursor: pointer; font-weight: bold; transition: 0.2s; }
.nav-btn:hover { border-color: #000; }
.btn-active { background: #000; color: #fff; border-color: #000; }

/* 动作网格 */
.exercise-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 25px; max-width: 1200px; margin: 0 auto; }
.action-card { border: 1px solid #f0f0f0; border-radius: 12px; cursor: pointer; transition: 0.3s; overflow: hidden; background: #fff; }
.action-card:hover { box-shadow: 0 10px 30px rgba(0,0,0,0.1); transform: translateY(-5px); }

.video-preview { position: relative; height: 180px; background: #000; }
.video-preview video { width: 100%; height: 100%; object-fit: cover; }
.hover-label { position: absolute; top:0; left:0; width:100%; height:100%; background: rgba(0,0,0,0.3); color: #fff; display: flex; align-items: center; justify-content: center; opacity: 0; transition: 0.3s; font-weight: bold; }
.action-card:hover .hover-label { opacity: 1; }

.action-info { padding: 15px; display: flex; justify-content: space-between; align-items: center; }
.level-badge { font-size: 12px; color: #888; background: #f5f5f5; padding: 2px 8px; border-radius: 4px; }

/* 弹窗核心 (仿 MuscleWiki) */
.wiki-modal { position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.9); z-index: 1000; display: flex; align-items: center; justify-content: center; }
.modal-inner { background: #fff; width: 90%; max-width: 1000px; max-height: 90vh; border-radius: 16px; overflow: hidden; position: relative; display: flex; flex-direction: column; }
.modal-close { position: absolute; top: 15px; right: 20px; font-size: 40px; border: none; background: none; cursor: pointer; color: #000; z-index: 10; }

.modal-layout { display: flex; flex-direction: column; height: 100%; overflow-y: auto; }
.main-video { background: #000; width: 100%; line-height: 0; }
.main-video video { width: 100%; max-height: 500px; }

.main-content { padding: 40px; }
.main-content h2 { font-size: 2rem; margin: 0 0 10px 0; }
.meta { color: #666; margin-bottom: 25px; display: flex; gap: 20px; }
.instruction-box { background: #f8f9fa; padding: 25px; border-radius: 12px; }
.steps-text { line-height: 1.8; color: #333; white-space: pre-line; font-size: 1.1rem; }

/* 过渡动画 */
.fade-enter-active, .fade-leave-active { transition: opacity 0.3s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }

.empty { text-align: center; margin-top: 100px; color: #999; }
</style>