export default function downloadTranscription (data) {
        const textBlob = new Blob([data], { type: 'text/plain' });
        const textURL = URL.createObjectURL(textBlob);
        const link = document.createElement('a');
        link.href = textURL;
        link.download = 'transcription.txt';
        link.click();
        URL.revokeObjectURL(textURL);
}