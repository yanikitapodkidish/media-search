import axios from 'axios'

export default async function uploadTaskByFile(fileName, fileDescription, store, router) {
    try {
        const formData = new FormData();
        const file = document.querySelector('#file');
        formData.append("file", file.files[0]);
        if (fileName == '') fileName = file.files[0].name;
        const response = await axios.post(`${process.env.VUE_APP_API_URL}/tasks/file?name=${fileName}&description=${fileDescription}`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data'
            }
        });
        return response;
    } catch (err) {
        if (err.status == 401) {
            store.commit('setToken', 'no_token_flag');
            router.push({ path: '/login' });
        };
        throw err;
    }
}