<template>
    <div class="input-wrapper" :class="{ 'focused': focused }">
        <!-- Иконка лупы слева, как в GitHub -->
        <div class="input-icon">
            <svg aria-hidden="true" height="16" viewBox="0 0 16 16" version="1.1" width="16" data-view-component="true" class="octicon octicon-search">
                <path d="M10.68 11.74a6 6 0 0 1-7.922-8.98 6 6 0 0 1 8.98 7.922l3.057 3.057a.75.75 0 1 1-1.06 1.06l-3.057-3.057Zm-4.35-.41a4.75 4.75 0 1 0 0-9.5 4.75 4.75 0 0 0 0 9.5Z"></path>
            </svg>
        </div>
        
        <input 
            :placeholder="inputPlaceholder" 
            ref="input"
            :value="modelValue" 
            @focus="focused = true" 
            @blur="focused = false" 
            @input="updateInput" 
            @keyup.enter="emitStartSearch"
            type="text"
            class="form-control"
        />
        
        <!-- Опционально: кнопка поиска справа (скрытая или явная), если нужна для клика мышкой -->
        <!-- <button v-if="modelValue" @click="emitStartSearch" class="search-btn">Найти</button> -->
    </div>
</template>

<script>
export default {
    name: "my-search-input",
    emits: ['search_click', 'update:modelValue'],
    props: {
        modelValue: String,
        inputPlaceholder: String,
    },
    data() {
        return {
            focused: false,
        }
    },
    methods: {
        updateInput(event) {
            this.$emit('update:modelValue', event.target.value);
        },
        emitStartSearch() {
            this.$emit('search_click', this.modelValue);
        },
    },
}
</script>

<style scoped>
.input-wrapper {
    display: flex;
    align-items: center;
    width: 100%;
    min-height: 32px;
    padding: 5px 12px;
    font-size: 14px;
    line-height: 20px;
    color: #24292f;
    vertical-align: middle;
    background-color: #ffffff;
    background-repeat: no-repeat;
    background-position: right 8px center;
    border: 1px solid #d0d7de;
    border-radius: 6px;
    box-shadow: inset 0 1px 0 rgba(208, 215, 222, 0.2);
    transition: 80ms cubic-bezier(0.33, 1, 0.68, 1);
    transition-property: color, background-color, box-shadow, border-color;
    box-sizing: border-box; /* Важно чтобы padding не ломал ширину */
}

/* Состояние фокуса - как в GitHub (синяя обводка) */
.input-wrapper.focused {
    border-color: #0969da;
    outline: none;
    box-shadow: 0 0 0 2px rgba(9, 105, 218, 0.3);
}

.input-icon {
    display: flex;
    align-items: center;
    margin-right: 8px;
    color: #57606a;
}

.octicon {
    fill: currentColor;
}

.form-control {
    flex: 1; /* Занимает все доступное место */
    border: none;
    background: transparent;
    font-size: 14px;
    color: inherit; /* Наследует цвет текста от родителя */
    outline: none;
    padding: 0;
    margin: 0;
    font-family: inherit;
}

.form-control::placeholder {
    color: #6e7781;
}

/* Кнопка "Найти" (если нужна) */
.search-btn {
    background: none;
    border: 1px solid #d0d7de;
    border-radius: 4px;
    cursor: pointer;
    font-size: 12px;
    padding: 2px 8px;
    color: #57606a;
    background-color: #f6f8fa;
    margin-left: 8px;
}
.search-btn:hover {
    background-color: #0969da;
    color: #fff;
    border-color: #0969da;
}
</style>
