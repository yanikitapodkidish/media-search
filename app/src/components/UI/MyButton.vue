<template>
    <button :class="['btn', `btn-${variant}`]">
        <slot></slot>
    </button>
</template>

<script>
export default {
    name: "my-button",
    props: {
        // Варианты: 'default' (серая), 'primary' (зеленая), 'danger' (красная)
        variant: {
            type: String,
            default: 'default'
        }
    }
}
</script>

<style scoped>
/* Базовые стили для всех кнопок */
.btn {
    position: relative;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    font-size: 14px;
    font-weight: 500;
    line-height: 20px;
    white-space: nowrap;
    vertical-align: middle;
    cursor: pointer;
    user-select: none;
    border: 1px solid;
    border-radius: 6px;
    appearance: none;
    padding: 5px 16px;
    transition: 0.2s cubic-bezier(0.3, 0, 0.5, 1);
    gap: 8px; /* Если внутри будет иконка */
}

/* --- ВАРИАНТ: DEFAULT (СЕРАЯ) --- */
/* Используется для "Закрыть", "Отмена", "Редактировать" */
.btn-default {
    color: #24292f;
    background-color: #f6f8fa;
    border-color: rgba(27, 31, 36, 0.15);
    box-shadow: 0 1px 0 rgba(27, 31, 36, 0.04), inset 0 1px 0 rgba(255, 255, 255, 0.25);
}

.btn-default:hover {
    background-color: #f3f4f6;
    border-color: rgba(27, 31, 36, 0.15);
}

.btn-default:active {
    background-color: #ebecf0;
    box-shadow: inset 0 1px 0 rgba(27, 31, 36, 0.1);
}

/* --- ВАРИАНТ: PRIMARY (ЗЕЛЕНАЯ) --- */
/* Используется для "Скачать", "Сохранить", "Создать" */
.btn-primary {
    color: #ffffff;
    background-color: #1f883d;
    border-color: rgba(27, 31, 36, 0.15);
    box-shadow: 0 1px 0 rgba(27, 31, 36, 0.1), inset 0 1px 0 rgba(255, 255, 255, 0.03);
}

.btn-primary:hover {
    background-color: #1a7f37;
}

.btn-primary:active {
    background-color: #187231; /* Чуть темнее при клике */
    box-shadow: inset 0 1px 0 rgba(0, 0, 0, 0.1); /* Эффект вдавливания */
}

/* --- ВАРИАНТ: DANGER (КРАСНАЯ) --- */
/* Используется для "Удалить", "Сбросить" */
.btn-danger {
    color: #cf222e;
    background-color: #f6f8fa;
    border-color: rgba(27, 31, 36, 0.15);
    box-shadow: 0 1px 0 rgba(27, 31, 36, 0.04);
}

.btn-danger:hover {
    color: #ffffff;
    background-color: #a40e26;
    border-color: rgba(27, 31, 36, 0.15);
}

/* Отключение кнопки (Disabled) */
.btn:disabled {
    color: #8c959f;
    background-color: #f6f8fa;
    border-color: rgba(27, 31, 36, 0.15);
    cursor: default;
    box-shadow: none;
}
</style>
