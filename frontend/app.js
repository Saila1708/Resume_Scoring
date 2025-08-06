document.addEventListener('DOMContentLoaded', function() {
  const form = document.getElementById('uploadForm');
  const fileInput = document.getElementById('resumeFile');
  const resultsSection = document.getElementById('results');
  const parsedDataDiv = document.getElementById('parsedData');
  const scoreReportDiv = document.getElementById('scoreReport');
  const errorDiv = document.getElementById('error');
  const jobDescInput = document.getElementById('jobDesc');

  form.addEventListener('submit', async function(e) {
    e.preventDefault();
    errorDiv.classList.add('hidden');
    resultsSection.classList.add('hidden');
    parsedDataDiv.innerHTML = '';
    scoreReportDiv.innerHTML = '';

    const file = fileInput.files[0];
    const jobDesc = jobDescInput.value.trim();
    if (!jobDesc) {
      showError('Please paste the job description.');
      return;
    }
    if (!file) {
      showError('Please select a file to upload.');
      return;
    }
    if (!['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain'].includes(file.type) && !file.name.endsWith('.docx')) {
      showError('Invalid file type. Please upload a PDF, DOCX, or TXT file.');
      return;
    }
    if (file.size > 5 * 1024 * 1024) { // 5MB limit
      showError('File is too large. Maximum allowed size is 5MB.');
      return;
    }

    const formData = new FormData();
    formData.append('resumeFile', file);
    formData.append('jobDesc', jobDesc);

    try {
      // TODO: Replace the URL below with your backend endpoint
      const response = await fetch('http://localhost:8000/upload', {
        method: 'POST',
        body: formData
      });
      if (!response.ok) {
        throw new Error('Failed to analyze resume.');
      }
      const data = await response.json();
      displayResults(data);
    } catch (err) {
      showError(err.message || 'An error occurred while uploading the file.');
    }
  });

  function displayResults(data) {
    resultsSection.classList.remove('hidden');
    parsedDataDiv.innerHTML = '<pre>' + JSON.stringify(data.parsed, null, 2) + '</pre>';
    scoreReportDiv.innerHTML = '<strong>Score:</strong> ' + data.score + '<br><br>' + (data.report || '');
  }

  function showError(msg) {
    errorDiv.textContent = msg;
    errorDiv.classList.remove('hidden');
  }
});