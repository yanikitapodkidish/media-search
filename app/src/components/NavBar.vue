<script setup>
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
const store = useStore();
const router = useRouter();

const logOut = () => {
    store.commit('setToken', 'no_token_flag');
    router.push({ path: '/login' })
}
</script>

<template>
    <nav class="navbar">
        <!-- Контейнер ограничивает ширину контента, чтобы он не разлетался по краям на 4K мониторах -->
        <div class="navbar-container">
            
            <!-- Левая часть: Лого + Меню -->
            <div class="navbar-left">
                <!-- Логотип (SVG "Octocat" или просто иконка) -->
                <a class="navbar-brand" @click.prevent="$router.push('/')">
                    <svg class="nav-logo" width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <!-- Лупа (круг + ручка) -->
                        <path fill-rule="evenodd" clip-rule="evenodd" d="M14 5C9.02944 5 5 9.02944 5 14C5 18.9706 9.02944 23 14 23C16.125 23 18.078 22.2635 19.6177 21.0319L24.2929 25.7071C24.6834 26.0976 25.3166 26.0976 25.7071 25.7071C26.0976 25.3166 26.0976 24.6834 25.7071 24.2929L21.0319 19.6177C22.2635 18.078 23 16.125 23 14C23 9.02944 18.9706 5 14 5ZM7 14C7 10.134 10.134 7 14 7C17.866 7 21 10.134 21 14C21 17.866 17.866 21 14 21C10.134 21 7 17.866 7 14Z" fill="white"/>
                        <!-- Звуковая волна внутри -->
                        <path d="M11 14L11 14" stroke="white" stroke-width="2" stroke-linecap="round"/>
                        <path d="M14 11V17" stroke="white" stroke-width="2" stroke-linecap="round"/>
                        <path d="M17 13V15" stroke="white" stroke-width="2" stroke-linecap="round"/>
                    </svg>
                </a>

                <div v-if="store.state.token != 'no_token_flag'" class="nav-items">
                    <!-- Заменили MyNavBtn на обычные ссылки с классами, так гибче -->
                    <a class="nav-link" @click.prevent="$router.push(`/search`)">Поиск</a>
                    <a class="nav-link" @click.prevent="$router.push(`/protocols`)">Файлы</a>
                    <a class="nav-link" @click.prevent="$router.push(`/upload`)">Загрузить</a>
                </div>
            </div>

            <!-- Правая часть: Логин/Выход -->
            <div class="navbar-right">
                <a v-if="store.state.token == 'no_token_flag'" class="nav-link" @click.prevent="$router.push(`/login`)">Войти</a>
                <a v-if="store.state.token != 'no_token_flag'" class="nav-link sign-out" @click.prevent="logOut">Выйти</a>
            </div>
        </div>
    </nav>
</template>

<style scoped>
.navbar {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 62px; /* Стандартная высота хедера GitHub */
    background-color: #24292f;
    color: rgba(255, 255, 255, 0.7);
    z-index: 1000;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
}

.navbar-container {
    display: flex;
    align-items: center;
    justify-content: space-between;
    width: 100%;
    max-width: 1280px; /* Ограничитель ширины контента (чтобы не было 65%) */
    margin: 0 auto;
    padding: 0 16px; /* Внутренние отступы */
    height: 100%;
    box-sizing: border-box;
}

.navbar-left {
    display: flex;
    align-items: center;
    gap: 16px; /* Отступ между лого и меню */
}

.navbar-brand {
    display: flex;
    align-items: center;
    color: #ffffff;
    cursor: pointer;
    margin-right: 8px;
}
.navbar-brand:hover {
    opacity: 0.8;
}

.octicon-mark {
    fill: currentColor;
}

.nav-items {
    display: flex;
    gap: 8px;
}

/* Ссылки меню */
.nav-link {
    font-weight: 600;
    font-size: 14px;
    line-height: 1.5;
    color: #ffffff;
    cursor: pointer;
    padding: 8px; /* Область клика */
    transition: color 0.2s;
    text-decoration: none;
    white-space: nowrap;
}

.nav-link:hover {
    color: rgba(255, 255, 255, 0.7); /* Чуть тусклее при наведении */
}

.sign-out {
    /* Можно выделить кнопку выхода, если хочется */
}

@media (max-width: 768px) {
    /* На мобилках можно уменьшить отступы или скрыть лишнее */
    .nav-link {
        font-size: 13px;
    }
}
</style>
