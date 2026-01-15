import axios from 'axios'

export default async function searchTaskByID(value, store, router) {
    try {
        const response = await axios.get(`${process.env.VUE_APP_API_URL}/tasks/${value}`);
        return response.data;
    } catch (error) {
        if (error.status == 401) {
            store.commit('setToken', 'no_token_flag');
            router.push({ path: '/login' });
        };
        return []
    }
}