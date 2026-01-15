import axios from 'axios'

export default async function getFile(file_link) {
    try {
        const response = await axios.get(`${file_link}`);
        return response.data
    } catch (err) {
        console.log(err);
    }
}