// JavaScript for Pneumonia Detection System

// Global flag to prevent multiple simultaneous uploads
let isUploading = false;

document.addEventListener('DOMContentLoaded', function() {
    const fileInput = document.getElementById('fileInput');
    const uploadArea = document.getElementById('uploadArea');
    const chooseFileBtn = document.getElementById('chooseFileBtn');
    const uploadForm = document.getElementById('uploadForm');
    const loadingSpinner = document.getElementById('loadingSpinner');
    const resultsSection = document.getElementById('resultsSection');

    // Handle file input change
    fileInput.addEventListener('change', handleFileSelect);

    // Handle drag and drop
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('drop', handleDrop);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    
    // Handle click on upload area (but not on the button)
    uploadArea.addEventListener('click', function(e) {
        // Only trigger if not clicking on the button
        if (e.target !== chooseFileBtn && !chooseFileBtn.contains(e.target)) {
            fileInput.click();
        }
    });
    
    // Handle button click separately
    chooseFileBtn.addEventListener('click', function(e) {
        e.stopPropagation(); // Prevent event bubbling
        fileInput.click();
    });

    function handleDragOver(e) {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    }
    
    function handleDragLeave(e) {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');
    }

    function handleDrop(e) {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            handleFileSelect();
        }
    }

    function handleFileSelect() {
        const file = fileInput.files[0];
        if (file && !isUploading) {
            // Validate file type
            if (!file.type.startsWith('image/')) {
                alert('Please select a valid image file (JPG, PNG, JPEG)');
                return;
            }

            // Set uploading flag
            isUploading = true;

            // Show loading spinner
            showLoading();

            // Upload and predict
            uploadAndPredict(file);
        }
    }

    function showLoading() {
        loadingSpinner.style.display = 'block';
        resultsSection.style.display = 'none';
    }

    function hideLoading() {
        loadingSpinner.style.display = 'none';
    }

    async function uploadAndPredict(file) {
        try {
            const formData = new FormData();
            formData.append('file', file);

            const response = await fetch('/predict', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const result = await response.json();
            
            hideLoading();
            displayResults(result);

        } catch (error) {
            console.error('Error:', error);
            hideLoading();
            alert('Error analyzing image: ' + error.message);
        } finally {
            // Reset uploading flag
            isUploading = false;
        }
    }

    function displayResults(result) {
        if (result.status === 'error') {
            alert('Error: ' + result.error);
            return;
        }

        // Show uploaded image
        const uploadedImage = document.getElementById('uploadedImage');
        const fileName = document.getElementById('fileName');
        
        uploadedImage.src = result.image_data;
        fileName.textContent = result.filename;

        // Display prediction result
        const predictionResult = document.getElementById('predictionResult');
        const prediction = result.prediction;
        const confidence = result.confidence;

        let resultClass = prediction === 'PNEUMONIA' ? 'danger' : 'success';
        let resultIcon = prediction === 'PNEUMONIA' ? 'exclamation-triangle' : 'check-circle';

        predictionResult.innerHTML = `
            <div class="alert alert-${resultClass} text-center">
                <i class="fas fa-${resultIcon} fa-2x mb-2"></i>
                <h4>${prediction}</h4>
                <p class="mb-0">Confidence: ${confidence}%</p>
            </div>
        `;

        // Update progress bars
        const normalPercentage = document.getElementById('normalPercentage');
        const pneumoniaPercentage = document.getElementById('pneumoniaPercentage');
        const normalProgress = document.getElementById('normalProgress');
        const pneumoniaProgress = document.getElementById('pneumoniaProgress');

        normalPercentage.textContent = result.probabilities.NORMAL + '%';
        pneumoniaPercentage.textContent = result.probabilities.PNEUMONIA + '%';
        
        normalProgress.style.width = result.probabilities.NORMAL + '%';
        pneumoniaProgress.style.width = result.probabilities.PNEUMONIA + '%';

        // Show results section
        resultsSection.style.display = 'block';
        
        // Scroll to results
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }
});

function resetForm() {
    // Reset form
    document.getElementById('uploadForm').reset();
    document.getElementById('resultsSection').style.display = 'none';
    document.getElementById('loadingSpinner').style.display = 'none';
    
    // Reset uploading flag (in case it's stuck)
    isUploading = false;
    
    // Scroll back to upload area
    document.querySelector('.hero-section').scrollIntoView({ behavior: 'smooth' });
}