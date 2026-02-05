require('dotenv').config();
const express = require('express');
const cors = require('cors');
const { searchJobsOnJobsDB } = require('./jobsdb-scraper');

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());
app.use(express.static('public'));

// Serve the main page
app.get('/', (req, res) => {
    res.send(`
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>JobsDB Hong Kong Job Search</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    max-width: 800px;
                    margin: 0 auto;
                    padding: 20px;
                    background-color: #f5f5f5;
                }
                .container {
                    background-color: white;
                    padding: 30px;
                    border-radius: 8px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }
                h1 {
                    color: #2c3e50;
                    text-align: center;
                }
                .form-group {
                    margin-bottom: 15px;
                }
                label {
                    display: block;
                    margin-bottom: 5px;
                    font-weight: bold;
                    color: #34495e;
                }
                input, select {
                    width: 100%;
                    padding: 10px;
                    border: 1px solid #ddd;
                    border-radius: 4px;
                    box-sizing: border-box;
                }
                button {
                    background-color: #3498db;
                    color: white;
                    padding: 12px 20px;
                    border: none;
                    border-radius: 4px;
                    cursor: pointer;
                    width: 100%;
                    font-size: 16px;
                }
                button:hover {
                    background-color: #2980b9;
                }
                .results {
                    margin-top: 20px;
                }
                .job-card {
                    border: 1px solid #eee;
                    padding: 15px;
                    margin-bottom: 15px;
                    border-radius: 5px;
                    background-color: #fafafa;
                }
                .job-title {
                    font-size: 18px;
                    font-weight: bold;
                    color: #2c3e50;
                    margin-bottom: 5px;
                }
                .job-company {
                    color: #7f8c8d;
                    font-weight: bold;
                }
                .job-details {
                    margin: 10px 0;
                    color: #34495e;
                }
                .job-salary {
                    color: #27ae60;
                    font-weight: bold;
                }
                .job-location {
                    color: #8e44ad;
                }
                .job-description {
                    margin-top: 10px;
                    color: #555;
                }
                .job-url {
                    margin-top: 10px;
                }
                .job-url a {
                    color: #3498db;
                    text-decoration: none;
                }
                .loading {
                    text-align: center;
                    padding: 20px;
                    color: #7f8c8d;
                }
                .error {
                    color: #e74c3c;
                    background-color: #fadbd8;
                    padding: 10px;
                    border-radius: 4px;
                    margin: 10px 0;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🔍 JobsDB Hong Kong Job Search</h1>
                <form id="jobSearchForm">
                    <div class="form-group">
                        <label for="keywords">Job Keywords:</label>
                        <input type="text" id="keywords" name="keywords" placeholder="e.g., software engineer, marketing manager" required>
                    </div>
                    <div class="form-group">
                        <label for="location">Location:</label>
                        <input type="text" id="location" name="location" placeholder="e.g., Hong Kong Island, Kowloon, New Territories">
                    </div>
                    <div class="form-group">
                        <label for="minSalary">Minimum Salary (HKD):</label>
                        <input type="number" id="minSalary" name="minSalary" placeholder="e.g., 20000">
                    </div>
                    <div class="form-group">
                        <label for="maxSalary">Maximum Salary (HKD):</label>
                        <input type="number" id="maxSalary" name="maxSalary" placeholder="e.g., 50000">
                    </div>
                    <div class="form-group">
                        <label for="industry">Industry:</label>
                        <input type="text" id="industry" name="industry" placeholder="e.g., IT, Finance, Healthcare">
                    </div>
                    <button type="submit">Search Jobs</button>
                </form>
                
                <div id="results" class="results"></div>
            </div>

            <script>
                document.getElementById('jobSearchForm').addEventListener('submit', async (e) => {
                    e.preventDefault();
                    
                    const formData = new FormData(e.target);
                    const keywords = formData.get('keywords');
                    const location = formData.get('location');
                    const minSalary = formData.get('minSalary');
                    const maxSalary = formData.get('maxSalary');
                    const industry = formData.get('industry');
                    
                    const params = {
                        keywords: keywords || undefined,
                        location: location || undefined,
                        salaryRange: {}
                    };
                    
                    if(minSalary) params.salaryRange.min = parseInt(minSalary);
                    if(maxSalary) params.salaryRange.max = parseInt(maxSalary);
                    if(Object.keys(params.salaryRange).length === 0) delete params.salaryRange;
                    
                    if(industry) params.industry = industry;
                    
                    const resultsDiv = document.getElementById('results');
                    resultsDiv.innerHTML = '<div class="loading">Searching for jobs...</div>';
                    
                    try {
                        const response = await fetch('/api/search', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json'
                            },
                            body: JSON.stringify(params)
                        });
                        
                        const data = await response.json();
                        
                        if(data.success) {
                            displayResults(data.jobs);
                        } else {
                            resultsDiv.innerHTML = '<div class="error">' + (data.error || 'An error occurred') + '</div>';
                        }
                    } catch (error) {
                        resultsDiv.innerHTML = '<div class="error">Failed to connect to server: ' + error.message + '</div>';
                    }
                });
                
                function displayResults(jobs) {
                    const resultsDiv = document.getElementById('results');
                    
                    if (jobs.length === 0) {
                        resultsDiv.innerHTML = '<p>No jobs found. Try different search criteria.</p>';
                        return;
                    }
                    
                    let html = '<h2>Job Results (' + jobs.length + ' found)</h2>';
                    
                    jobs.forEach(function(job) {
                        html += '<div class="job-card">' +
                            '<div class="job-title">' + (job.title || 'N/A') + '</div>' +
                            '<div class="job-company">' + (job.company || 'N/A') + '</div>' +
                            '<div class="job-details">' +
                                '<span class="job-salary">' + (job.salary || 'Salary not specified') + '</span> | ' +
                                '<span class="job-location">' + (job.location || 'Location not specified') + '</span>' +
                            '</div>' +
                            '<div class="job-description">' + (job.description || 'No description available') + '</div>' +
                            '<div class="job-url"><a href="' + (job.url || '#') + '" target="_blank">View Job Details</a></div>' +
                        '</div>';
                    });
                    
                    resultsDiv.innerHTML = html;
                }
            </script>
        </body>
        </html>
    `);
});

// API endpoint to search for jobs
app.post('/api/search', async (req, res) => {
    try {
        const { keywords, salaryRange, industry, location } = req.body;

        // Validate input
        if (!keywords) {
            return res.status(400).json({
                success: false,
                error: 'Keywords are required'
            });
        }

        // Prepare parameters
        const params = {
            keywords,
            salaryRange: salaryRange || {},
            industry: industry || '',
            location: location || ''
        };

        console.log('Searching for jobs with params:', params);

        // Call the job search function
        const jobs = await searchJobsOnJobsDB(params);

        res.json({
            success: true,
            jobs: jobs,
            count: jobs.length
        });
    } catch (error) {
        console.error('Error in job search API:', error);
        res.status(500).json({
            success: false,
            error: error.message || 'Internal server error'
        });
    }
});

// Health check endpoint
app.get('/health', (req, res) => {
    res.json({
        status: 'OK',
        timestamp: new Date().toISOString(),
        service: 'JobsDB Search API'
    });
});

app.listen(PORT, () => {
    console.log(`🚀 Job Search Server running on http://localhost:${PORT}`);
    console.log(`📖 Access the web interface at http://localhost:${PORT}`);
    console.log(`📡 API endpoint: POST /api/search`);
    console.log(`❤️  Health check: GET /health`);
});