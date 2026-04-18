<template>
    <input 
        class="form-control"
        :class="{ 'file-input': $attrs.type === 'file' }"
        :value="modelValue" 
        @input="updateInput" 
        v-bind="$attrs"
    />
</template>

<script>
export default {
    name: "my-input",
    props: {
        modelValue: [String, Number],
    },
    methods: {
        updateInput(event) {
            this.$emit('update:modelValue', event.target.value);
        }
    }
}
</script>

<style scoped>
.form-control {
    width: 100%;
    padding: 6px 12px;
    font-size: 14px;
    line-height: 20px;
    color: #24292f;
    background-color: #ffffff;
    border: 1px solid #d0d7de;
    border-radius: 6px;
    box-shadow: inset 0 1px 0 rgba(208, 215, 222, 0.2);
    transition: 0.2s cubic-bezier(0.3, 0, 0.5, 1);
    outline: none;
    box-sizing: border-box;
}

/* Фокус: темно-серый вместо синего */
.form-control:focus {
    border-color: #24292f;
    box-shadow: 0 0 0 2px rgba(36, 41, 47, 0.1);
}

.form-control::placeholder {
    color: #6e7781;
}

/* Спец. стиль для файл-инпута */
.file-input {
    padding: 6px;
    background-color: #f6f8fa; 
    cursor: pointer;
}

/* Стилизация кнопки "Выберите файл" - СЕРАЯ (Secondary) */
.file-input::file-selector-button {
    margin-right: 12px;
    border: 1px solid rgba(27, 31, 36, 0.15);
    background-color: #f6f8fa; /* Серый фон */
    color: #24292f;           /* Темный текст */
    padding: 4px 10px;
    border-radius: 6px;
    cursor: pointer;
    font-size: 13px;
    font-weight: 500;
    transition: 0.2s;
    box-shadow: 0 1px 0 rgba(27, 31, 36, 0.04);
}

.file-input::file-selector-button:hover {
    background-color: #f3f4f6;
    border-color: rgba(27, 31, 36, 0.15);
}
</style>
