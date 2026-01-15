<template>
    <div class="flash flash-error">
        <!-- SVG иконка "Alert" из набора GitHub Octicons -->
        <svg 
            class="octicon" 
            viewBox="0 0 16 16" 
            version="1.1" 
            width="16" 
            height="16" 
            aria-hidden="true"
        >
            <path d="M6.457 1.047c.659-1.234 2.427-1.234 3.086 0l6.082 11.378A1.75 1.75 0 0 1 14.082 15H1.918a1.75 1.75 0 0 1-1.543-2.575Zm1.763.707a.25.25 0 0 0-.44 0L1.698 13.132a.25.25 0 0 0 .22.368h12.164a.25.25 0 0 0 .22-.368Zm.53 3.996v2.5a.75.75 0 0 1-1.5 0v-2.5a.75.75 0 0 1 1.5 0ZM9 11a1 1 0 1 1-2 0 1 1 0 0 1 2 0Z"></path>
        </svg>
        
        <div class="flash-content">
            <slot></slot>
        </div>
    </div>
</template>

<script>
export default {
    name: "my-warning-text",
}
</script>

<style scoped>
.flash {
    position: relative;
    padding: 16px;
    border: 1px solid;
    border-radius: 6px;
    display: flex;
    align-items: flex-start; /* Выравнивание по верху, если текста много */
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
    font-size: 14px;
    line-height: 1.5;
}

/* Стиль Error/Warning (Красный) */
.flash-error {
    color: #cf222e;           /* GitHub Red Text */
    background-color: #ffebe9; /* GitHub Red Background */
    border-color: rgba(207, 34, 46, 0.15);
}

.octicon {
    fill: currentColor; /* Иконка берет цвет текста */
    margin-right: 12px;
    flex-shrink: 0;     /* Чтобы иконку не сжимало */
    margin-top: 3px;    /* Оптическая компенсация по высоте строки */
}

.flash-content {
    flex: 1; /* Текст занимает всё оставшееся место */
    font-weight: 500; /* Чуть жирнее для важности */
}
</style>
