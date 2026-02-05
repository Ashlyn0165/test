/**
 * Job Search Utilities
 * 职位搜索工具模块：用于从JobsDB香港网站搜索职位
 */

const axios = require('axios');
const cheerio = require('cheerio'); // 用于解析HTML
const logger = require('../config/logger');

/**
 * 根据用户输入参数构建JobsDB搜索URL
 * @param {Object} params - 搜索参数
 * @param {string} params.keywords - 职位关键词
 * @param {Object} params.salaryRange - 薪资范围 {min: number, max: number}
 * @param {string} params.industry - 行业
 * @param {string} params.location - 地区
 * @returns {string} 搜索URL
 */
function buildJobsDBSearchUrl(params) {
    const baseUrl = 'https://hk.jobsdb.com';
    const queryParams = [];

    // 添加关键词参数
    if (params.keywords) {
        queryParams.push(`q=${encodeURIComponent(params.keywords)}`);
    }

    // 添加地区参数 - JobsDB使用数字编码
    if (params.location) {
        // 这里需要映射地点名称到对应的数字编码
        // 例如：香港岛=1, 九龙=2, 新界=3, 湾仔=4, 中环=5等
        const locationMap = {
            'hk island': '1',
            'kowloon': '2',
            'new territories': '3',
            'wan chai': '4',
            'central': '5',
            'admiralty': '6',
            'causeway bay': '7',
            'north point': '8',
            'quarry bay': '9',
            'sai wan ho': '10',
            'shau kei wan': '11',
            'chai wan': '12',
            'siu sai wan': '13',
            'tai koo': '14',
            'tuen mun': '15',
            'yuen long': '16',
            'tai po': '17',
            'sha tin': '18',
            'fanling': '19',
            'sheung shui': '20',
            'north lantau': '21',
            'south lantau': '22',
            'tsuen wan': '23',
            'kowloon tong': '24',
            'mong kok': '25',
            'yau ma tei': '26',
            'jordan': '27',
            'tst': '28',
            'shek o': '29',
            'stanley': '30',
            'aberdeen': '31',
            'pok fu lam': '32',
            'happy valley': '33',
            'mid-levels': '34',
            'so kon po': '35',
            'repulse bay': '36',
            'shek pip': '37'
        };

        const locationCode = locationMap[params.location.toLowerCase()] || params.location;
        if (locationCode) {
            queryParams.push(`rl=${locationCode}`);
        }
    }

    // 添加行业参数 - JobsDB使用数字编码
    if (params.industry) {
        const industryMap = {
            'information technology': '1',
            'banking': '2',
            'finance': '3',
            'accounting': '4',
            'sales': '5',
            'marketing': '6',
            'human resources': '7',
            'customer service': '8',
            'manufacturing': '9',
            'logistics': '10',
            'retail': '11',
            'hospitality': '12',
            'property': '13',
            'insurance': '14',
            'legal': '15',
            'medical': '16',
            'education': '17',
            'design': '18',
            'media': '19',
            'admin': '20',
            'consulting': '21',
            'construction': '22',
            'engineering': '23',
            'science': '24',
            'social services': '25',
            'ngo': '26',
            'tourism': '27',
            'transportation': '28',
            'trading': '29',
            'wholesale': '30',
            'import export': '31',
            'telecommunications': '32',
            'aviation': '33',
            'shipping': '34',
            'utilities': '35',
            'aerospace': '36',
            'agriculture': '37',
            'mining': '38',
            'oil gas': '39',
            'renewable energy': '40',
            'pharmaceuticals': '41',
            'biotechnology': '42',
            'real estate': '43',
            'security': '44',
            'government': '45',
            'law enforcement': '46',
            'military': '47',
            'research': '48',
            'qa': '49',
            'secretarial': '50',
            'clerical': '51',
            'freelance': '52',
            'part time': '53',
            'internship': '54',
            'contract': '55',
            'temporary': '56',
            'outsourcing': '57',
            'volunteer': '58'
        };

        const industryCode = industryMap[params.industry.toLowerCase()] || params.industry;
        if (industryCode) {
            queryParams.push(`in=${industryCode}`);
        }
    }

    // 添加薪资范围参数
    if (params.salaryRange && params.salaryRange.min) {
        queryParams.push(`sal=${params.salaryRange.min}`);
    }

    if (params.salaryRange && params.salaryRange.max) {
        queryParams.push(`sal_max=${params.salaryRange.max}`);
    }

    // 组合URL
    const queryString = queryParams.join('&');
    return queryString ? `${baseUrl}/jobs?${queryString}` : `${baseUrl}/jobs`;
}

/**
 * 从JobsDB页面提取职位列表
 * @param {string} html - 页面HTML内容
 * @returns {Array} 职位列表
 */
function extractJobsFromHtml(html) {
    const $ = cheerio.load(html);
    const jobs = [];

    // 查找职位列表项 - 根据JobsDB的页面结构调整选择器
    $('.sc-45479b91-0').each((index, element) => {
        const jobElement = $(element);

        // 提取职位标题
        const title = jobElement.find('h2 a').first().text().trim() ||
            jobElement.find('h3 a').first().text().trim() ||
            jobElement.find('[data-testid="job-title"]').first().text().trim();

        // 提取公司名称
        const company = jobElement.find('[data-testid="job-company"]').first().text().trim() ||
            jobElement.find('.sc-bdvvaa').first().text().trim() ||
            jobElement.find('span').filter(function () {
                return $(this).text().includes('•');
            }).first().prev().text().trim();

        // 提取工作地点
        const location = jobElement.find('[data-testid="job-location"]').first().text().trim() ||
            jobElement.find('.sc-bdvvaa').eq(1).text().trim() ||
            jobElement.find('span').filter(function () {
                return $(this).text().includes('•');
            }).eq(1).text().replace('•', '').trim();

        // 提取薪资信息
        const salary = jobElement.find('[data-testid="job-salary"]').first().text().trim() ||
            jobElement.find('span').filter(function () {
                return $(this).text().includes('$') || $(this).text().toLowerCase().includes('salary');
            }).first().text().trim();

        // 提取工作类型
        const type = jobElement.find('[data-testid="job-type"]').first().text().trim() ||
            jobElement.find('span').filter(function () {
                return $(this).text().toLowerCase().includes('full time') ||
                    $(this).text().toLowerCase().includes('part time') ||
                    $(this).text().toLowerCase().includes('permanent') ||
                    $(this).text().toLowerCase().includes('contract');
            }).first().text().trim();

        // 提取发布日期
        const date = jobElement.find('[data-testid="job-date"]').first().text().trim() ||
            jobElement.find('time').first().attr('datetime') ||
            jobElement.find('time').first().text().trim();

        // 提取职位链接
        const link = jobElement.find('h2 a').attr('href') ||
            jobElement.find('h3 a').attr('href') ||
            jobElement.find('a').first().attr('href');

        if (title) {
            jobs.push({
                title: title,
                company: company,
                location: location,
                salary: salary,
                type: type,
                date: date,
                link: link ? (link.startsWith('http') ? link : `https://hk.jobsdb.com${link}`) : '',
                source: 'JobsDB HK'
            });
        }
    });

    // 如果上面的选择器没有找到任何职位，尝试其他常见的选择器模式
    if (jobs.length === 0) {
        $('article').each((index, element) => {
            const jobElement = $(element);

            const title = jobElement.find('h2').first().text().trim() ||
                jobElement.find('h3').first().text().trim();

            if (title) {
                const company = jobElement.find('span').eq(0).text().trim();
                const location = jobElement.find('span').eq(1).text().trim();
                const salary = jobElement.find('span').filter(function () {
                    return $(this).text().includes('$');
                }).first().text().trim();

                jobs.push({
                    title: title,
                    company: company,
                    location: location,
                    salary: salary,
                    type: '',
                    date: '',
                    link: '',
                    source: 'JobsDB HK'
                });
            }
        });
    }

    return jobs;
}

/**
 * 搜索JobsDB职位
 * @param {Object} searchParams - 搜索参数
 * @param {string} searchParams.keywords - 职位关键词
 * @param {Object} searchParams.salaryRange - 薪资范围 {min: number, max: number}
 * @param {string} searchParams.industry - 行业
 * @param {string} searchParams.location - 地区
 * @param {number} searchParams.page - 页码 (默认为1)
 * @returns {Promise<Array>} 职位列表
 */
async function searchJobsDB(searchParams) {
    try {
        const searchUrl = buildJobsDBSearchUrl(searchParams);
        logger.info(`Searching JobsDB with URL: ${searchUrl}`);

        // 设置请求头以模拟真实浏览器
        const headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        };

        const response = await axios.get(searchUrl, {
            headers,
            timeout: 10000 // 10秒超时
        });

        if (response.status !== 200) {
            throw new Error(`HTTP ${response.status}: Failed to fetch jobs`);
        }

        const jobs = extractJobsFromHtml(response.data);
        logger.info(`Found ${jobs.length} jobs from JobsDB`);

        return jobs;
    } catch (error) {
        logger.error(`Error searching JobsDB: ${error.message}`);
        throw error;
    }
}

module.exports = {
    searchJobsDB,
    buildJobsDBSearchUrl,
    extractJobsFromHtml
};