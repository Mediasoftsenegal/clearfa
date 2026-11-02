javascript
function djangoFileBrowser(field_name, url, type, win) {
    tinyMCE.activeEditor.windowManager.openUrl({
        title: 'FileBrowser',
        url: '/admin/filebrowser/browse/?pop=2&type=' + type,
        width: 800,
        height: 600,
        onMessage: function(dialogApi, details) {
            if (details.mceAction === 'fileSelected') {
                win.document.getElementById(field_name).value = details.content;
                dialogApi.close();
            }
        }
    });
    return false;
}