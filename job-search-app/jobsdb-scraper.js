const puppeteer = require('puppeteer');
const axios = require('axios');

/**
 * Searches for jobs on JobsDB Hong Kong
 * @param {Object} params - Search parameters
 * @param {string} params.keywords - Job keywords to search for
 * @param {Object} params.salaryRange - Expected salary range {min: number, max: number}
 * @param {string} params.industry - Industry to search in
 * @param {string} params.location - Location to search in
 * @returns {Array} Array of job listings
 */
async function searchJobsOnJobsDB(params) {
    const { keywords, salaryRange, industry, location } = params;

    // Array to store job results
    const jobs = [];

    try {
        // Launch Puppeteer browser
        const browser = await puppeteer.launch({
            headless: true,
            args: ['--no-sandbox', '--disable-setuid-sandbox']
        });
        const page = await browser.newPage();

        // Set user agent to avoid detection
        await page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36');

        // Construct search URL
        let searchUrl = `https://hk.jobsdb.com/jobs/${encodeURIComponent(keywords || '')}`;

        if (location) {
            // JobsDB uses location in the URL path
            searchUrl += `?locations=${encodeURIComponent(location)}`;
        }

        // Navigate to the search page
        console.log(`Searching for jobs: ${searchUrl}`);
        await page.goto(searchUrl, {
            waitUntil: 'networkidle2',
            timeout: 30000
        });

        // Wait for job listings to load
        await page.waitForSelector('[data-testid="job-card"]', { timeout: 10000 });

        // Extract job data
        const jobListings = await page.evaluate(() => {
            const jobElements = document.querySelectorAll('[data-testid="job-card"]');
            const jobs = [];

            jobElements.forEach(element => {
                try {
                    // Extract job title
                    const titleElement = element.querySelector('h2 a') || element.querySelector('a[data-testid="job-title"]');
                    const title = titleElement ? titleElement.textContent.trim() : '';

                    // Extract company
                    const companyElement = element.querySelector('[data-testid="job-company"]') || element.querySelector('.job-company');
                    const company = companyElement ? companyElement.textContent.trim() : '';

                    // Extract location
                    const locationElement = element.querySelector('[data-testid="job-location"]') || element.querySelector('.job-location');
                    const locationText = locationElement ? locationElement.textContent.trim() : '';

                    // Extract salary
                    const salaryElement = element.querySelector('[data-testid="job-salary"]') || element.querySelector('.job-salary');
                    const salary = salaryElement ? salaryElement.textContent.trim() : '';

                    // Extract job description snippet
                    const descElement = element.querySelector('[data-testid="job-description"]') || element.querySelector('.job-description');
                    const description = descElement ? descElement.textContent.trim() : '';

                    // Extract job URL
                    const jobLink = titleElement ? titleElement.href : '';

                    // Only add if we have at least a title
                    if (title) {
                        jobs.push({
                            title,
                            company,
                            location: locationText,
                            salary,
                            description,
                            url: jobLink,
                            postedDate: null // JobsDB sometimes shows relative dates
                        });
                    }
                } catch (error) {
                    console.error('Error extracting job data:', error);
                    // Continue to next element if one fails
                }
            });

            return jobs;
        });

        // Filter results based on salary range if provided
        let filteredJobs = jobListings;
        if (salaryRange && (salaryRange.min || salaryRange.max)) {
            filteredJobs = jobListings.filter(job => {
                if (!salaryRange.min && !salaryRange.max) return true;

                const salaryText = job.salary.toLowerCase();

                // Extract numeric salary values from the salary string
                const salaryNumbers = salaryText.match(/\d{1,3}(?:,\d{3})*/g) || [];

                if (salaryNumbers.length > 0) {
                    // Convert to numbers and get min/max from the salary range
                    const salaryValues = salaryNumbers.map(num => parseInt(num.replace(/,/g, '')));
                    const minSalaryInJob = Math.min(...salaryValues);
                    const maxSalaryInJob = Math.max(...salaryValues);

                    // Check if the job's salary fits in the requested range
                    if (salaryRange.min && salaryRange.max) {
                        return minSalaryInJob >= salaryRange.min && maxSalaryInJob <= salaryRange.max;
                    } else if (salaryRange.min) {
                        return maxSalaryInJob >= salaryRange.min;
                    } else if (salaryRange.max) {
                        return minSalaryInJob <= salaryRange.max;
                    }
                }

                // If we can't parse the salary, include it anyway
                return true;
            });
        }

        // Close the browser
        await browser.close();

        console.log(`Found ${filteredJobs.length} jobs`);
        return filteredJobs;

    } catch (error) {
        console.error('Error during job search:', error);

        // Fallback: try alternative approach using direct HTTP requests
        try {
            // This is a simplified fallback - in reality, JobsDB likely requires JavaScript rendering
            const response = await axios.get(`https://hk.jobsdb.com/jobs/${encodeURIComponent(keywords || '')}`, {
                headers: {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }
            });

            // Since JobsDB is heavily JavaScript-based, this fallback won't work well
            // We'll return an empty array with a warning
            console.warn('Direct HTTP request approach failed - JobsDB requires JavaScript rendering');
            return [];
        } catch (fallbackError) {
            console.error('Fallback method also failed:', fallbackError);
            throw error;
        }
    }
}

/**
 * Alternative function to search jobs using HTTP requests (may not work with JobsDB due to heavy JS)
 * This function is provided as an example for sites that don't rely heavily on JavaScript
 */
async function searchJobsHTTP(keywords, salaryRange, industry, location) {
    // This approach would typically work for simpler sites
    // For JobsDB, Puppeteer approach is more reliable

    const queryParams = new URLSearchParams();
    if (keywords) queryParams.append('query', keywords);
    if (location) queryParams.append('location', location);
    if (industry) queryParams.append('industry', industry);

    // This is a placeholder - actual JobsDB API/params would be different
    const searchUrl = `https://example.jobsdb.api/search?${queryParams.toString()}`;

    try {
        const response = await axios.get(searchUrl, {
            headers: {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
        });

        // Process the response according to JobsDB's actual API format
        return response.data.results || [];
    } catch (error) {
        console.error('HTTP search failed:', error);
        throw error;
    }
}

module.exports = {
    searchJobsOnJobsDB
};