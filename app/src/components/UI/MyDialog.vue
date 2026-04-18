<template>
  <!-- Телепортируем модалку в body, чтобы избежать проблем с z-index и вложенностью -->
  <!-- Если Vue 3, лучше использовать <teleport to="body">. Если Vue 2, оставь div -->
  <div class="dialog-overlay" v-if="showFlag.trim() !== ''" @click="closeDialog">
    <div class="dialog-container" @click.stop>
      <slot></slot>
    </div>
  </div>
</template>

<script>
import { useStore } from 'vuex';

export default {
  name: "my-dialog",
  props: {
    showFlag: {
      type: String,
      default: '',
    },
  },
  setup() {
    const store = useStore();
    const closeDialog = () => {
        store.commit('setShowDialogWindowType', '');
    };
    return { closeDialog };
  }
}
</script>

<style scoped>
.dialog-overlay {
  position: fixed;
  top: 0;
  bottom: 0;
  right: 0;
  left: 0;
  background: rgba(27, 31, 36, 0.5); /* GitHub style dimming */
  backdrop-filter: blur(2px); /* Легкий блюр фона (опционально) */
  display: flex;
  justify-content: center;
  align-items: center; /* Центрирование по вертикали */
  z-index: 9999;
  padding: 16px; /* Чтобы на мобилках не прилипало к краям */
}

.dialog-container {
  /* Мы убрали тут background: white и border. 
     Теперь стиль задает сам компонент внутри (TaskCard). 
     Dialog только позиционирует. */
  max-height: 90vh; /* Чтобы не вылезало за экран по высоте */
  overflow-y: auto; /* Скролл если контент слишком высокий */
  border-radius: 6px; /* На всякий случай скругляем скроллбар */
  box-shadow: 0 8px 24px rgba(140, 149, 159, 0.2); /* Тень для всплывающего окна */
}

/* 
   ВАЖНО: Если ты используешь этот диалог для компонентов, у которых НЕТ своего фона (просто текст),
   то им нужно будет добавить фон. Но для TaskCard это идеально.
*/
</style>
