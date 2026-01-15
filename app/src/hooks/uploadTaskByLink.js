import axios from 'axios'

export default async function uploadTaskByLink(fileName, fileDescription, fileLink, store, router) {
    try {
        if (fileName === '') fileName = fileLink.replace(/^.*[\\/]/, '');
        const response = await axios.post(`${process.env.VUE_APP_API_URL}/tasks/link?name=${fileName}&description=${fileDescription}&link=${fileLink}`);
        console.log(response.data);
        return response.data;
    } catch (err) {
        console.error(err);
        if (err.status == 401) {
            store.commit('setToken', 'no_token_flag');
            router.push({ path: '/login' });
        };
        throw err;
    }
}