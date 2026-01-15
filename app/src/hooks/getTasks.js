import axios from 'axios'

export default async function getTasks(page, amount, store, router) {
    try {
        const response = await axios.post(`${process.env.VUE_APP_API_URL}/tasks?page=${page}&amount=${amount}`);
        return response.data
    } catch (err) {
        console.log(err);
        if (err.status == 401) {
            store.commit('setToken', 'no_token_flag');
            router.push({ path: '/login' });
        };
        return [];
    }
}