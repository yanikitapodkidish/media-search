<template>
    <select @change="changeSelectedOption">
        <option v-for="option in options" :key="option" :value="option">{{ option }}</option>
    </select>
</template>

<script>
export default {
    name: "my-select",
    props: {
        options: {
            type: Array,
            default: () => [],
        },
        placeholder: String,
    },
    methods: {
        changeSelectedOption(event) {
            this.$emit('update', event.target.value);
        }
    }
}
</script>

<style scoped>
select {
    padding: 14px;
    border: 2px solid #2a52be;
    border-radius: 5px;
    font-size: medium;
    color: #2a52be;
}
</style>