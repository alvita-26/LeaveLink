/**
 * Utility to trigger a file download from a Blob response
 * @param {Blob} blob - The blob data from the server
 * @param {string} filename - The name to save the file as
 */
export const triggerDownload = (blob, filename) => {
    const url = window.URL.createObjectURL(new Blob([blob]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    link.parentNode.removeChild(link);
    window.URL.revokeObjectURL(url);
};
