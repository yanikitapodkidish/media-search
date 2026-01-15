<template>
    <textarea 
        ref="textareaRef"
        class="form-control"
        :value="modelValue" 
        @input="updateInput" 
        maxlength="1000" 
        :placeholder="placeholder"
        v-bind="$attrs"
    ></textarea>
</template>

<script>
export default {
    name: "my-text-area",
    props: {
        modelValue: String,
        placeholder: String,
    },
    methods: {
        updateInput(event) {
            this.$emit('update:modelValue', event.target.value);
            this.autoResize(event.target);
        },
        autoResize(el) {
            el.style.height = 'auto'; // Сброс, чтобы уменьшить если текст удалили
            el.style.height = el.scrollHeight + 'px'; // Установка новой высоты
        }
    },
    mounted() {
        // Подстройка высоты при загрузке, если там уже есть текст
        if (this.$refs.textareaRef) {
            this.autoResize(this.$refs.textareaRef);
        }
    }
}
</script>

<style scoped>
.form-control {
    width: 100%;
    min-height: 120px; /* Чуть больше стартовая высота */
    padding: 12px;     /* Больше воздуха внутри */
    font-size: 14px;
    line-height: 1.6;
    color: #24292f;
    background-color: #ffffff;
    border: 1px solid #d0d7de;
    border-radius: 6px;
    box-shadow: inset 0 1px 0 rgba(208, 215, 222, 0.2);
    transition: 0.2s cubic-bezier(0.3, 0, 0.5, 1);
    outline: none;
    resize: none; /* Отключаем ручной ресайз, так как есть авто */
    overflow: hidden; /* Скрываем скроллбар, так как растет высота */
    font-family: inherit;
    box-sizing: border-box;
}

/* Фокус: вместо синего (#0969da) делаем черный/темно-серый */
.form-control:focus {
    border-color: #24292f; 
    box-shadow: 0 0 0 2px rgba(36, 41, 47, 0.1); /* Мягкая тень вместо резкой обводки */
}

.form-control::placeholder {
    color: #6e7781;
}
</style>
