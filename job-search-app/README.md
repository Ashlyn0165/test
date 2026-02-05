# 🚀 JobsDB Hong Kong Job Search

A Node.js application that searches for jobs on JobsDB Hong Kong based on user-provided parameters including keywords, salary range, industry, and location.

## ✨ Features

- **Keyword Search**: Search for jobs using specific job titles or skills
- **Location Filtering**: Filter jobs by location (e.g., Hong Kong Island, Kowloon)
- **Salary Range**: Specify minimum and maximum expected salary
- **Industry Filtering**: Filter jobs by industry sector
- **Web Interface**: User-friendly web interface to perform searches
- **API Endpoint**: RESTful API for programmatic access
- **Detailed Results**: Get job title, company, salary, location, and description

## 🛠️ Tech Stack

- **Node.js**: Runtime environment
- **Express**: Web framework
- **Puppeteer**: Browser automation for web scraping
- **Axios**: HTTP client
- **HTML/CSS/JavaScript**: Frontend interface

## 📦 Installation

1. **Clone or download the project**
   ```bash
   cd d:/Project/job-search-app
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start the server**
   ```bash
   npm start
   ```

4. **Open in browser**
   ```
   http://localhost:3000
   ```

## 🚀 Usage

### Web Interface

1. Open `http://localhost:3000` in your browser
2. Enter job keywords (required)
3. Optionally specify location, salary range, and industry
4. Click "Search Jobs" to retrieve results

### API Usage

Make a POST request to `/api/search` with the following JSON payload:

```json
{
  "keywords": "software engineer",
  "location": "Hong Kong",
  "salaryRange": {
    "min": 30000,
    "max": 80000
  },
  "industry": "Information Technology"
}
```

Example using curl:
```bash
curl -X POST http://localhost:3000/api/search \
  -H "Content-Type: application/json" \
  -d '{
    "keywords": "software engineer",
    "location": "Hong Kong",
    "salaryRange": {
      "min": 30000,
      "max": 80000
    }
  }'
```

## 📋 API Endpoints

- `GET /` - Web interface for job search
- `POST /api/search` - Search for jobs (JSON payload required)
- `GET /health` - Health check endpoint

## ⚠️ Important Notes

- **Respect robots.txt**: This tool is designed for personal use only
- **Rate Limiting**: Be respectful of the JobsDB servers and don't make excessive requests
- **Terms of Service**: Make sure to comply with JobsDB's terms of service
- **Blocking Prevention**: JobsDB may block automated requests; if this happens, consider using delays between requests or using a different IP

## 📁 Project Structure

```
job-search-app/
├── jobsdb-scraper.js     # Main scraping logic
├── server.js             # Express server and API
├── test.js              # Test script
├── package.json         # Dependencies
└── README.md           # This file
```

## 🧪 Testing

Run the test script to verify the functionality:
```bash
node test.js
```

## 🤝 Contributing

Feel free to fork, modify, and improve this application!

## 📄 License

MIT License

---

**Built with ❤️ using Node.js and Puppeteer**