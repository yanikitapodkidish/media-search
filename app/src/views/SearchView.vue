<script setup>
import axios from 'axios'
import { ref, onMounted, computed } from 'vue'
import { useStore } from 'vuex'
import getTranscription from '@/hooks/getTranscription'
import getFile from '@/hooks/getFile'
import searchTasks from '@/hooks/searchTasks'
import searchTasksByID from '@/hooks/searchTaskByID'
import downloadTranscription from '@/hooks/downloadTranscription'
import TaskCard from '@/components/TaskCard.vue'
import { useRouter } from 'vue-router'

const router = useRouter();
const store = useStore();
const hasSearched = ref(false);
const searchQuery = ref('');
const searchResults = ref([]);

const tasks = ref([]);
const tasksPage = ref(1);
const tasksPerPageAmount = 5;

const startSearch = async (value) => {
    if (!value) return;
    hasSearched.value = true;

    // Выполняем поиск
    searchResults.value = await searchTasks(value, store, router);

    // Извлекаем уникальные task_id
    const uniqueTaskIds = [...new Set(searchResults.value.map(result => result.task_id))];

    // Очищаем tasks перед заполнением (если нужно)
    tasks.value = [];

    // Загружаем задачи по task_id
    for (const task_id of uniqueTaskIds) {
        const task = await searchTasksByID(task_id, store, router);
        tasks.value.push(task);
        console.log(tasks)
    }
};

// Обработчик нажатия на Enter
const handleEnter = (event) => {
    // Передаем значение searchQuery в startSearch
    startSearch(searchQuery.value);
};

const openTaskCard = (task_id) => {
    store.commit('setDialogComponentsProps', { 'task_id': task_id });
    store.commit('setShowDialogWindowType', 'task_card');
}

const getTranscriptionByID = async (task_id) => {
    // Загружаем задачи по task_id
    for (const task of tasks.value) {
        if (task_id === task.task_id) {
            return task.transcription_link;
        }
    }
    return null; //TODO: Добавить обработчик возврата null
}

// const handleTranscriptionClick = async (task_id) => {
//     const link = await getTranscriptionByID(task_id);
//     const transcription_text = await getTranscription(link, store, router);
//     downloadTranscription(transcription_text);
// }

const groupedSearchResults = computed(() => {
    return searchResults.value.reduce((acc, result) => {
        if (!acc[result.task_id]) {
            acc[result.task_id] = [];
        }
        acc[result.task_id].push(result);
        return acc;
    }, {});
});

onMounted(async () => {
    axios.defaults.headers.common['Authorization'] = `Bearer ${store.state.token}`;
})
</script>

<template>
    <div class="page-container">
        <!-- Заголовок страницы -->
        <div class="page-header">
            <h1>Поиск по транскриптам</h1>
            <div class="subhead-description">
                Найдите ключевые слова и фразы внутри всех ваших протоколов.
            </div>
        </div>

        <!-- Поисковая строка -->
        <div class="search-section">
            <my-search-input 
                v-model="searchQuery" 
                class="search-input-full" 
                :inputPlaceholder="'Найти...'"
                @search_click="startSearch" 
            ></my-search-input>
        </div>
        
        <!-- Результаты -->
        <div v-if="tasks.length > 0" class="results-container">
            <div class="results-meta">
                Найдено совпадений в {{ tasks.length }} файлах
            </div>

            <!-- Блок для каждого файла (как в GitHub Code Search) -->
            <div class="boxed-group" v-for="task in tasks" :key="task.task_id">
                
                <!-- Хедер карточки: Название файла и кнопка -->
                <div class="boxed-group-header">
                    <div class="header-title">
                        <!-- Иконка файла для красоты -->
                        <svg class="octicon-file" viewBox="0 0 16 16" width="16" height="16"><path d="M2 1.75C2 .784 2.784 0 3.75 0h6.586c.464 0 .909.184 1.237.513l2.914 2.914c.329.328.513.773.513 1.237v9.586A1.75 1.75 0 0 1 13.25 16h-9.5A1.75 1.75 0 0 1 2 14.25V1.75Zm1.75-.25a.25.25 0 0 0-.25.25v12.5c0 .138.112.25.25.25h9.5a.25.25 0 0 0 .25-.25V4.664a.25.25 0 0 0-.073-.177l-2.914-2.914a.25.25 0 0 0-.177-.073H3.75Z"></path></svg>
                        <a class="task-link" @click.prevent="openTaskCard(task.task_id)">{{ task.name }}</a>
                    </div>
                    <!-- Кнопка "Открыть" - делаем маленькой и аккуратной -->
                    <my-button class="btn-sm" @click="openTaskCard(task.task_id)">Открыть</my-button>
                </div>

                <!-- Список совпадений (Chunks) -->
                <div class="code-results">
                    <div class="code-row" v-for="searchResult in groupedSearchResults[task.task_id]" :key="searchResult.id">
                        <!-- Можно добавить номер строки, если он есть, или просто иконку цитаты -->
                        <div class="blob-num">
                            <svg class="octicon-quote" viewBox="0 0 16 16" width="14" height="14"><path d="M1.75 2.5h10.5a.75.75 0 0 1 0 1.5H1.75a.75.75 0 0 1 0-1.5Zm0 5h10.5a.75.75 0 0 1 0 1.5H1.75a.75.75 0 0 1 0-1.5Zm0 5h10.5a.75.75 0 0 1 0 1.5H1.75a.75.75 0 0 1 0-1.5Z"></path></svg>
                        </div>
                        <div class="blob-code">
                            {{ searchResult.chunk }}
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Empty State (если искали, но ничего не нашли) -->
        <div v-else-if="hasSearched && tasks.length === 0" class="empty-state">
            <h3>Ничего не найдено</h3>
            <p>Попробуйте изменить поисковый запрос.</p>
        </div>
        <div v-else-if="!hasSearched" class="empty-state">
            <p>Введите запрос для начала поиска</p>
        </div>
    </div>

    <!-- Диалоговое окно (без изменений) -->
    <my-dialog :showFlag="$store.state.showDialogWindowType">
        <TaskCard 
            v-if="$store.state.showDialogWindowType === 'task_card'"
            :task_id="$store.state.dialogComponentsProps.task_id"
            @task-deleted="startSearch(searchQuery)" 
        />
        <!-- Обрати внимание: я добавил @task-deleted="startSearch...", 
             чтобы если ты удалишь файл из поиска, список обновился. 
             Это сработает, если ты внедрил emit из прошлой задачи. -->
    </my-dialog>
</template>

<style scoped>
/* Основной контейнер - унифицируем с ProtocolsView */
.page-container {
    max-width: 960px;
    width: 100%;
    margin: 0 auto;
    padding-top: 80px; /* Отступ от хедера */
    padding-bottom: 40px;
    padding-left: 24px;
    padding-right: 24px;
    box-sizing: border-box;
}

/* Заголовки */
.page-header {
    margin-bottom: 24px;
    border-bottom: 1px solid #d0d7de;
    padding-bottom: 16px;
}

.page-header h1 {
    font-size: 24px;
    font-weight: 400; /* GitHub использует более тонкие заголовки */
    margin: 0 0 8px 0;
    color: #24292f;
}

.subhead-description {
    font-size: 14px;
    color: #57606a;
}

/* Поиск */
.search-section {
    margin-bottom: 24px;
}

/* Пытаемся растянуть твой компонент my-search-input */
.search-input-full {
    width: 100%;
    max-width: 600px; /* Не даем ему быть бесконечно широким */
}

/* Результаты */
.results-meta {
    font-size: 14px;
    font-weight: 600;
    color: #24292f;
    margin-bottom: 16px;
}

/* Boxed Group - стиль "карточки" для каждого файла */
.boxed-group {
    border: 1px solid #d0d7de;
    border-radius: 6px;
    margin-bottom: 24px; /* Отступ между карточками файлов */
    background-color: #fff;
    overflow: hidden; /* Чтобы углы не срезались */
}

/* Хедер группы (название файла) */
.boxed-group-header {
    background-color: #f6f8fa;
    padding: 10px 16px;
    border-bottom: 1px solid #d0d7de;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.header-title {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 14px;
    font-weight: 600;
    color: #0969da; /* GitHub link color */
}

.octicon-file {
    fill: #57606a;
}

.task-link {
    cursor: pointer;
    text-decoration: none;
    color: #0969da;
}
.task-link:hover {
    text-decoration: underline;
}

/* Содержимое (Чанки) */
.code-results {
    padding: 0;
}

.code-row {
    display: flex;
    padding: 12px 16px;
    border-bottom: 1px solid #f0f3f6; /* Очень легкая разделительная линия */
    font-size: 13px;
    line-height: 1.5;
    color: #24292f;
    font-family: ui-monospace, SFMono-Regular, SF Mono, Menlo, Consolas, Liberation Mono, monospace; /* Шрифт кода */
}

.code-row:last-child {
    border-bottom: none;
}

.code-row:hover {
    background-color: #fff8c5; /* Желтоватая подсветка при наведении, как в поиске GitHub */
}

.blob-num {
    min-width: 24px;
    color: #57606a;
    padding-right: 12px;
    user-select: none;
    display: flex;
    justify-content: center;
    padding-top: 2px;
}

.octicon-quote {
    fill: #d0d7de;
}

.blob-code {
    word-wrap: break-word;
    /* white-space: pre-wrap; Сохраняем переносы, если они есть */
    white-space: normal;
    flex: 1;
}

/* Empty State */
.empty-state {
    text-align: center;
    padding: 40px;
    color: #57606a;
}

/* Утилиты для кнопки (если my-button поддерживает классы) */
.btn-sm {
    font-size: 12px;
    padding: 4px 12px;
}
</style>
