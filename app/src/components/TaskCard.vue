<script setup>
import axios from 'axios'
import { ref, onMounted, computed } from 'vue' // Добавил computed для чистоты шаблона
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import getTranscription from '@/hooks/getTranscription'
import downloadTranscription from '@/hooks/downloadTranscription'
import deleteTask from '@/hooks/deleteTask'
import restartTask from '@/hooks/restartTask'

// Компоненты UI (предполагаем, что они глобальные или импортированы)
// Если MyButton поддерживает проброс классов, мы будем этим пользоваться.

const task = ref({});
const transcription = ref('');
const router = useRouter();
const store = useStore();
const props = defineProps({
    task_id: { type: String, required: true },
});

// Логика конвертации даты осталась прежней
const dateConverter = (date_string) => {
    if (!date_string) return '—';
    const convertedDate = new Date(Date.parse(date_string));
    const pad = (n) => (n < 10 ? '0' + n : n);
    return `${pad(convertedDate.getDate())}.${pad(convertedDate.getMonth() + 1)}.${convertedDate.getFullYear()} ` +
           `${pad(convertedDate.getHours())}:${pad(convertedDate.getMinutes())}`;
}

const getTaskById = async () => {
    try {
        const response_card = await axios.get(`${process.env.VUE_APP_API_URL}/tasks/${props.task_id}`);
        task.value = response_card.data;

        // Тут лучше не мутировать пришедшие данные, но для совместимости оставим как есть
        task.value.created_at = dateConverter(task.value.created_at);
        task.value.updated_at = dateConverter(task.value.updated_at);

        if (response_card.data.status == 'completed') transcription.value = await getTranscription(task.value.transcription_link, store, router);
    } catch (error) {
        if (error.status == 401) {
            store.commit('setToken', 'no_token_flag');
            router.push({ path: '/login' });
        };
    }
}

// Вспомогательное свойство для статуса, чтобы убрать логику из шаблона
const statusConfig = computed(() => {
    switch (task.value.status) {
        case 'completed': return { text: 'Выполнена', class: 'status-success' };
        case 'processing': return { text: 'В обработке', class: 'status-processing' };
        case 'failed': return { text: 'Ошибка', class: 'status-failed' };
        case 'created': return { text: 'Создана', class: 'status-created' };
        default: return { text: 'Неизвестно', class: 'status-default' };
    }
});


const emit = defineEmits(['task-deleted']);

// Оберни deleteTask
const handleDeleteTask = async () => {
    // 1. Спрашиваем подтверждение у пользователя
    const isConfirmed = window.confirm("Вы действительно хотите удалить этот транскрипт? Это действие необратимо.");
    if (!isConfirmed) {
        return; // Если нажал "Отмена", просто выходим
    }

    try {
        const result = await deleteTask(task.value.task_id);
        if (result) {
            store.commit('setShowDialogWindowType', '');
            emit('task-deleted', task.value.task_id);
        }
    } catch (e) {
        console.error("Ошибка при удалении:", e);
        alert("Не удалось удалить задачу.");
    }
}

onMounted(async () => {
    axios.defaults.headers.common['Authorization'] = `Bearer ${store.state.token}`;
    await getTaskById();
})
</script>

<template>
    <div class="card-container">
        <!-- Header: Заголовок и Статус -->
        <header class="card-header">
            <div class="header-main">
                <h2 class="task-title">{{ task.name || 'Без названия' }}</h2>
                <span :class="['status-badge', statusConfig.class]">
                    {{ statusConfig.text }}
                </span>
            </div>
            <!-- Кнопки управления задачей (удалить/рестарт) вынесем в header или сразу под него -->
            <div class="header-actions">
                <my-button 
                    v-if="task.status === 'failed'" 
                    class="btn-sm btn-outline" 
                    @click="restartTask(task.task_id)"
                >
                    Перезапустить
                </my-button>
                <button 
                    class="link-danger" 
                    @click="handleDeleteTask"
                >
                    Удалить задачу
                </button>
            </div>
        </header>

        <!-- Body: Мета-данные -->
        <div class="card-body">
            <div class="meta-grid">
                <div class="meta-item">
                    <span class="meta-label">Описание</span>
                    <span class="meta-value description">
                        {{ task.description && task.description !== 'empty' ? task.description : 'Описание отсутствует' }}
                    </span>
                </div>
                
                <div class="meta-item">
                    <span class="meta-label">Создано</span>
                    <span class="meta-value">{{ task.created_at }}</span>
                </div>

                <div class="meta-item">
                    <span class="meta-label">Изменено</span>
                    <span class="meta-value">{{ task.updated_at }}</span>
                </div>

                <div class="meta-item full-width">
                    <span class="meta-label">Файл</span>
                    <a :href="task.file_link" target="_blank" class="file-link">
                        {{ task.file_link }}
                    </a>
                </div>
            </div>

            <!-- Transcription Area -->
            <div v-if="transcription" class="transcription-section">
                <div class="transcription-header">
                    <h3>Результат транскрибации</h3>
                    <my-button 
                        class="btn-sm"
                        variant="primary"
                        @click="downloadTranscription(transcription)"
                    >
                        Скачать .txt
                    </my-button>
                </div>
                
                <div class="transcription-viewer">
                    <card-text-area 
                        disabled 
                        v-model="transcription"
                        class="transcription-input"
                    ></card-text-area>
                </div>
            </div>
        </div>

        <!-- Footer: Закрытие -->
        <footer class="card-footer">
            <my-button 
                variant="default"
                @click="store.commit('setShowDialogWindowType', '')"
            >
                Закрыть
            </my-button>
        </footer>
    </div>
</template>

<style scoped>
/* Reset & Base */
* {
    box-sizing: border-box;
}

.card-container {
    background: #ffffff;
    border: 1px solid #d0d7de;
    border-radius: 6px;
    box-shadow: 0 3px 6px rgba(140, 149, 159, 0.15);
    
    /* ИЗМЕНЕНИЯ ТУТ */
    width: 100%;           /* Пытаемся занять все место */
    max-width: 900px;      /* Но не шире 900px */
    min-width: 600px;      /* И не уже 600px (это предотвратит сплющивание) */
    
    margin: 0 auto;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    color: #24292f;
    
    /* На всякий случай, если он внутри flex */
    flex-shrink: 0; 
}

/* Header */
.card-header {
    background-color: #f6f8fa;
    border-bottom: 1px solid #d0d7de;
    padding: 16px;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}

.header-main {
    display: flex;
    align-items: center;
    gap: 12px;
}

.task-title {
    margin: 0;
    font-size: 20px;
    font-weight: 600;
}

.header-actions {
    display: flex;
    align-items: center;
    gap: 16px;
}

/* Status Badges (GitHub style) */
.status-badge {
    display: inline-block;
    padding: 2px 10px;
    font-size: 12px;
    font-weight: 500;
    line-height: 18px;
    border-radius: 2em;
    border: 1px solid transparent;
}

.status-success {
    color: #1a7f37;
    background-color: #dafbe1;
    border-color: rgba(26, 127, 55, 0.15);
}

.status-processing {
    color: #9a6700;
    background-color: #fff8c5;
    border-color: rgba(154, 103, 0, 0.15);
}

.status-failed {
    color: #cf222e;
    background-color: #ffebe9;
    border-color: rgba(207, 34, 46, 0.15);
}

.status-created {
    color: #0969da;
    background-color: #ddf4ff;
    border-color: rgba(9, 105, 218, 0.15);
}

/* Body & Meta Grid */
.card-body {
    padding: 16px;
}

.meta-grid {
    display: grid;
    grid-template-columns: 1fr 1fr; /* Две колонки */
    gap: 16px;
    margin-bottom: 24px;
}

.meta-item {
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.meta-item.full-width {
    grid-column: 1 / -1;
}

.meta-label {
    font-size: 12px;
    font-weight: 600;
    color: #57606a;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.meta-value {
    font-size: 14px;
    line-height: 1.5;
}

.description {
    color: #24292f;
}

.file-link {
    color: #0969da;
    text-decoration: none;
    word-break: break-all;
}

.file-link:hover {
    text-decoration: underline;
}

/* Transcription Section */
.transcription-section {
    margin-top: 24px;
    border-top: 1px solid #d0d7de;
    padding-top: 16px;
}

.transcription-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}

.transcription-header h3 {
    margin: 0;
    font-size: 16px;
    font-weight: 600;
}

.transcription-viewer {
    /* Стилизация контейнера вокруг text-area */
    border: 1px solid #d0d7de;
    border-radius: 6px;
    overflow: hidden;
}

/* Глубокий селектор, если my-text-area рендерит внутри себя textarea */
.transcription-input :deep(textarea), 
.transcription-input {
    width: 100%;
    min-height: 300px;
    border: none !important; /* Убираем бордер у самого инпута, т.к. он есть у контейнера */
    background-color: #f6f8fa;
    padding: 12px;
    font-family: ui-monospace, SFMono-Regular, SF Mono, Menlo, Consolas, Liberation Mono, monospace;
    font-size: 13px;
    line-height: 1.45;
    resize: vertical;
    outline: none;
    color: #24292f;
}

/* Footer */
.card-footer {
    padding: 16px;
    background-color: #f6f8fa;
    border-top: 1px solid #d0d7de;
    display: flex;
    justify-content: flex-end;
    border-bottom-left-radius: 6px;
    border-bottom-right-radius: 6px;
}

/* Utilities for Buttons */
.link-danger {
    background: none;
    border: none;
    color: #cf222e;
    cursor: pointer;
    font-size: 14px;
    padding: 0;
}
.link-danger:hover {
    text-decoration: underline;
}

/* Если нужно немного подправить стили твоих компонентов через классы */
.btn-sm {
    font-size: 12px;
    padding: 4px 12px;
}
</style>
