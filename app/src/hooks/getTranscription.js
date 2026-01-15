import axios from 'axios'

export default async function getTranscription(transcription_link, store, router) {
    try {
        const response = await axios.get(`${process.env.VUE_APP_API_URL}/${transcription_link}`);
        return response.data
    } catch (err) {
        console.log(err);
        if (err.status == 401) {
            store.commit('setToken', 'no_token_flag');
            router.push({ path: '/login' });
        };
    }
}