const express = require('express');
const app = express();
const PORT = 4230;

// Middleware to serve static files
app.use(express.static('public'));

// Routes
app.get('/', (req, res) => {
    res.sendFile(__dirname + '/public/index.html');
});

app.get('/api/time', (req, res) => {
    res.json({
        time: new Date().toLocaleString(),
        message: 'Hello from the network!'
    });
});

// Start server on all network interfaces (0.0.0.0)
app.listen(PORT, '0.0.0.0', () => {
    console.log(`Server is running on http://localhost:${PORT}`);
    console.log(`Access from network: http://<your-ip-address>:${PORT}`);
});
