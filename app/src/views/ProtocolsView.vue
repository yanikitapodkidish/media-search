<script setup>
import axios from 'axios'
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import TaskCard from '@/components/TaskCard.vue'
import getTasks from '@/hooks/getTasks'

const router = useRouter();
const store = useStore();
const tasks = ref([]);
const tasksPage = ref(1);
const tasksPerPageAmount = 14;
let cacheProcessingLength = 0;

// ... (Твоя логика без изменений) ...
// Единственное, я добавлю computed хелпер для иконок статуса
const getStatusIcon = (status) => {
    switch(status) {
        case 'completed': return 'check-circle'; // Успех
        case 'failed': return 'x-circle';        // Ошибка
        case 'processing': return 'dot-fill';    // В процессе (можно анимацию)
        default: return 'clock';                 // Очередь
    }
}

const getStatusClass = (status) => {
    switch(status) {
        case 'completed': return 'color-success';
        case 'failed': return 'color-danger';
        case 'processing': return 'color-attention';
        default: return 'color-neutral';
    }
}

// ... (Таймеры и методы пагинации без изменений) ...
const timerId = setInterval(async () => {
    try {
        const response = await axios.get(`${process.env.VUE_APP_API_URL}/tasks/status`);
        if (cacheProcessingLength != response.data.length) {
            cacheProcessingLength = response.data.length;
            tasks.value = await getTasks(tasksPage.value, tasksPerPageAmount, store, router);
        }
    } catch (err) {
        if (err.status == 401) {
            store.commit('setToken', 'no_token_flag');
            router.push({ path: '/login' });
        };
    }
}, 10000);

const openTaskCard = (task_id) => {
    store.commit('setDialogComponentsProps', { 'task_id': task_id });
    store.commit('setShowDialogWindowType', 'task_card');
}

const handleTaskDeleted = (taskId) => {
    // Удаляем задачу из локального массива
    const taskIndex = tasks.value.findIndex(t => t.task_id === taskId);
    if (taskIndex !== -1) {
        tasks.value.splice(taskIndex, 1);
    }
}

const nextPage = async () => {
    tasksPage.value++;
    tasks.value = await getTasks(tasksPage.value, tasksPerPageAmount, store, router);
}

const prevPage = async () => {
    tasksPage.value--;
    tasks.value = await getTasks(tasksPage.value, tasksPerPageAmount, store, router);
}

onMounted(async () => {
    axios.defaults.headers.common['Authorization'] = `Bearer ${store.state.token}`;
    tasks.value = await getTasks(tasksPage.value, tasksPerPageAmount, store, router);
})

onUnmounted(() => clearInterval(timerId))
</script>

<template>
    <div class="page-container">
        <!-- Заголовок -->
        <div class="page-header">
            <h1>Мои файлы</h1>
        </div>

        <!-- Boxed List Container -->
        <div class="boxed-group">
            <div class="boxed-group-header">
                <!-- Заголовок списка (как в GitHub Issues) -->
                <div class="header-left">
                    <span class="text-bold">{{ tasks.length }} задач</span>
                </div>
            </div>

            <div v-if="tasks.length > 0">
                <div class="boxed-list-item" v-for="task in tasks" :key="task.task_id">
                    <!-- Иконка статуса слева -->
                    <div class="item-status">
                        <!-- SVG иконки для статусов -->
                        <svg v-if="task.status === 'completed'" class="octicon color-success" viewBox="0 0 16 16" width="16" height="16"><path d="M13.78 4.22a.75.75 0 0 1 0 1.06l-7.25 7.25a.75.75 0 0 1-1.06 0L2.22 9.28a.751.751 0 0 1 .018-1.042.751.751 0 0 1 1.042-.018L6 10.94l6.72-6.72a.75.75 0 0 1 1.06 0Z"></path></svg>
                        <svg v-else-if="task.status === 'failed'" class="octicon color-danger" viewBox="0 0 16 16" width="16" height="16"><path d="M2.343 13.657A8 8 0 1 1 13.657 2.343 8 8 0 0 1 2.343 13.657ZM6.03 4.97a.75.75 0 0 0-1.06 1.06L6.94 8 4.97 10.03a.75.75 0 1 0 1.06 1.06L8 9.06l1.97 1.97a.75.75 0 1 0 1.06-1.06L9.06 8l1.97-1.97a.75.75 0 1 0-1.06-1.06L8 6.94 6.03 4.97Z"></path></svg>
                        <svg v-else-if="task.status === 'processing'" class="octicon color-attention spin" viewBox="0 0 16 16" width="16" height="16"><path d="M8 12a4 4 0 1 1 0-8 4 4 0 0 1 0 8Zm0-1.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5Zm5.657-8.157a8 8 0 1 1-11.314 0 .75.75 0 1 0 1.06 1.06 6.5 6.5 0 1 0 9.192 0 .75.75 0 1 0 1.062-1.06Z"></path></svg>
                        <svg v-else class="octicon color-neutral" viewBox="0 0 16 16" width="16" height="16"><path d="M8 0a8 8 0 1 1 0 16A8 8 0 0 1 8 0ZM1.5 8a6.5 6.5 0 1 0 13 0 6.5 6.5 0 0 0-13 0Zm7-3.25v2.992l2.028.812a.75.75 0 0 1-.557 1.392l-2.5-1A.751.751 0 0 1 7 8.25v-3.5a.75.75 0 0 1 1.5 0Z"></path></svg>
                    </div>

                    <!-- Основной контент -->
                    <div class="item-content">
                        <a href="#" @click.prevent="openTaskCard(task.task_id)" class="item-title">
                            {{ task.name }}
                        </a>
                        <div class="item-meta">
                            <span v-if="task.status === 'failed'">Ошибка обработки</span>
                            <span v-else-if="task.status === 'processing'">Обрабатывается...</span>
                            <span v-else>Добавлено недавно <!-- Тут можно дату вывести, если есть --></span>
                        </div>
                    </div>

                    <!-- Кнопка действия (Опционально, можно убрать если клика по тайтлу хватает) -->
                    <div class="item-actions">
                        <my-button class="btn-sm" @click="openTaskCard(task.task_id)">Открыть</my-button>
                    </div>
                </div>
            </div>
            
            <!-- Empty State -->
            <div v-else class="empty-state">
                <p>Список задач пуст.</p>
            </div>
        </div>

        <!-- Pagination -->
        <div class="pagination-container">
            <my-button :disabled="tasksPage <= 1" @click="prevPage" class="btn-sm">Назад</my-button>
            <span class="pagination-info">Страница {{ tasksPage }}</span>
            <my-button :disabled="tasks.length < tasksPerPageAmount" @click="nextPage" class="btn-sm">Вперед</my-button>
        </div>
    </div>

    <my-dialog :showFlag="$store.state.showDialogWindowType">
        <TaskCard
            v-if="$store.state.showDialogWindowType === 'task_card'"
            :task_id="$store.state.dialogComponentsProps.task_id"
            @task-deleted="handleTaskDeleted"
        />
    </my-dialog>
</template>

<style scoped>
/* Container Layout */
.page-container {
    max-width: 960px;        /* Но не шире стандарта GitHub */
    min-width: 500px;        /* Как ты просил: минимум 800px */
    width: 100%;       /* Гарантируем, что займет всю ширину */
    margin: 0 auto;
    padding-top: 100px;
    padding-bottom: 40px;
    padding-left: 24px;
    padding-right: 24px;
    /* ...остальное без изменений... */
}

.page-header {
    margin-bottom: 16px;
}
.page-header h1 {
    font-size: 24px;
    font-weight: 400;
}

/* Boxed Group (Список) */
.boxed-group {
    border: 1px solid #d0d7de;
    border-radius: 6px;
    background-color: #fff;
}

.boxed-group-header {
    background-color: #f6f8fa;
    padding: 16px;
    border-bottom: 1px solid #d0d7de;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-size: 14px;
    font-weight: 600;
}

.boxed-list-item {
    display: flex;
    padding: 16px; /* Больше воздуха */
    border-bottom: 1px solid #d0d7de;
    align-items: flex-start; /* Выравнивание по верху для многострочных названий */
}

.boxed-list-item:last-child {
    border-bottom: none;
    border-bottom-left-radius: 6px;
    border-bottom-right-radius: 6px;
}

.boxed-list-item:hover {
    background-color: #f6f8fa;
}

/* Статусы (Иконки) */
.item-status {
    margin-right: 16px;
    padding-top: 2px; /* Оптическая компенсация */
}

.octicon {
    fill: currentColor;
}
.color-success { color: #1a7f37; }
.color-danger { color: #cf222e; }
.color-attention { color: #9a6700; }
.color-neutral { color: #6e7781; }

.spin {
    animation: spin 2s linear infinite;
}
@keyframes spin { 100% { transform: rotate(360deg); } }

/* Контент строки */
.item-content {
    flex: 1; /* Занимает всё доступное место */
    display: flex;
    flex-direction: column;
}

.item-title {
    font-size: 16px;
    font-weight: 600;
    color: #24292f;
    text-decoration: none;
    margin-bottom: 4px;
}
.item-title:hover {
    color: #0969da;
    text-decoration: none;
}

.item-meta {
    font-size: 12px;
    color: #57606a;
}

/* Действия справа */
.item-actions {
    margin-left: 16px;
}

/* Empty State */
.empty-state {
    padding: 32px;
    text-align: center;
    color: #57606a;
}

/* Pagination */
.pagination-container {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 16px;
    margin-top: 20px;
}

.pagination-info {
    font-size: 14px;
    color: #57606a;
}
</style>
