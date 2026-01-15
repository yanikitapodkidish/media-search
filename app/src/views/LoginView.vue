<script setup>
import axios from 'axios'
import { onMounted, ref } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'

const username = ref('');
const password = ref('');
const store = useStore();
const router = useRouter();

const getToken = async () => {
  try {
    const response = await axios.post(`${process.env.VUE_APP_API_URL}/login?username=${username.value}&password=${password.value}`);
    store.commit('setToken', response.data.access_token);
    axios.defaults.headers.common['Authorization'] = `Bearer ${store.state.token}`;
    username.value = '';
    password.value = '';
    router.push({ path: '/protocols' });
  } catch (err) {
    console.error(err);
  }
}

onMounted(async () => {
  try {
    axios.defaults.headers.common['Authorization'] = `Bearer ${store.state.token}`;
    await axios.get(`${process.env.VUE_APP_API_URL}/protected`);
    router.push({ path: '/protocols' });
  }
  catch (err) {
    console.log(err);
    if (err.status == 401) {
      store.commit('setToken', 'no_token_flag');
      router.push({ path: '/login' });
    };
  }
})
</script>

<template>
  <div class="content">
    <my-input v-model="username" type="text" placeholder="Введите имя пользователя" @keyup.enter="getToken"></my-input>
    <my-input v-model="password" type="password" placeholder="Введите пароль" @keyup.enter="getToken"></my-input>
    <my-button @click="getToken">Войти</my-button>
  </div>

</template>
<style scoped>
.content {
  width: 250px;
  margin: 0 auto;
  margin-top: 60px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: end;
}

.content>* {
  margin: 10px 0;
  width: 100%;
}

.content>*:last-child {
  width: 50%;
}
</style>