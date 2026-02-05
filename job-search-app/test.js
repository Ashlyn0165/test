const { searchJobsOnJobsDB } = require('./jobsdb-scraper');

// Test the job search function
async function testJobSearch() {
    console.log('Testing job search function...');

    try {
        // Example search parameters
        const searchParams = {
            keywords: 'software engineer',  // Job keywords
            location: 'Hong Kong',          // Location
            salaryRange: {                 // Salary range (optional)
                min: 30000,               // Minimum salary in HKD
                max: 80000                // Maximum salary in HKD
            },
            industry: 'Information Technology'  // Industry (optional)
        };

        console.log('Searching for jobs with parameters:', searchParams);

        // Perform the search
        const results = await searchJobsOnJobsDB(searchParams);

        console.log(`\nFound ${results.length} jobs:`);

        // Display first 5 results
        results.slice(0, 5).forEach((job, index) => {
            console.log(`\n--- Job ${index + 1} ---`);
            console.log(`Title: ${job.title}`);
            console.log(`Company: ${job.company}`);
            console.log(`Location: ${job.location}`);
            console.log(`Salary: ${job.salary}`);
            console.log(`Description: ${job.description.substring(0, 100)}...`); // First 100 chars
            console.log(`URL: ${job.url}`);
        });

        if (results.length === 0) {
            console.log('No jobs found with the given criteria.');
            console.log('Note: JobsDB may block automated requests. If this happens:');
            console.log('- The site might require solving CAPTCHA');
            console.log('- Your IP might be temporarily blocked');
            console.log('- Consider using a different approach or waiting before retrying');
        }

    } catch (error) {
        console.error('Error during job search:', error.message);
        console.error('Stack trace:', error.stack);
    }
}

// Run the test
testJobSearch();