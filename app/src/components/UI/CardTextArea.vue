<template>
    <textarea :value="modelValue" @input="updateInput" type="text" maxlength="1000" :placeholder="placeholder"></textarea>
</template>

<script>
export default {
    name: "card-text-area",
    props: {
        modelValue: String,
        placeholder: String,
    },
    methods: {
        updateInput(event) {
            this.$emit('update:modelValue', event.target.value);
        }
    },
}
</script>

<style scoped>
textarea {
    padding: 15px;
    border: 2px solid #2a52be;
    border-radius: 5px;
    font-size: medium;
    color: #2a52be;
    resize: none;
}
</style>