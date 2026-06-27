async function uploadFile(event) {
    if (event) event.preventDefault(); 

    console.log("Uploading ...");
    const service_input = document.getElementById('service-name');
    const file_input = document.getElementById('file-upload');

    // 2. Null-safe check
    if (!file_input || !file_input.files || file_input.files.length === 0) {
        alert('Please select a file first.');
        return;
    }

    const service_name = service_input.value;
    const file = file_input.files[0];
    const formData = new FormData();
    formData.append('file', file); // Make sure Flask is looking for request.files['file']
    formData.append('service_name', service_name)

    try {
        const response = await fetch('/dashboard/upload', {
            method: 'POST',
            body: formData
        });

        // 3. Catch Flask 400/500 HTTP errors manually
        if (!response.ok) {
            throw new Error(`Server responded with status: ${response.status}`);
        }

        const data = await response.json();    
        // 4. Actually tell the user it worked!
        console.log('Success:', data);
        alert('File uploaded successfully!');

    } catch (error) {
        console.error('Upload failed:', error);
        alert('Something went wrong sending the file to the server.');
    }
}