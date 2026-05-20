import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import { Client, LocalAuth } from 'whatsapp-web.js';
import qrcode from 'qrcode-terminal';

dotenv.config();

const app = express();
const port = process.env.PORT || 3001;

app.use(cors());
app.use(express.json());

// Initialize WhatsApp Client
const client = new Client({
    authStrategy: new LocalAuth(),
    puppeteer: {
        args: ['--no-sandbox', '--disable-setuid-sandbox']
    }
});

client.on('qr', (qr) => {
    console.log('[WhatsApp] Scan this QR Code to login:');
    qrcode.generate(qr, { small: true });
});

client.on('ready', () => {
    console.log('🚀 [WhatsApp] Client is ready!');
});

client.on('authenticated', () => {
    console.log('✅ [WhatsApp] Authenticated successfully');
});

client.on('auth_failure', (msg) => {
    console.error('❌ [WhatsApp] Authentication failure:', msg);
});

client.initialize();

app.get('/health', (req, res) => {
    res.json({ 
        status: 'ok', 
        service: 'whatsapp-microservice',
        authenticated: client.info !== undefined
    });
});

app.post('/send-message', async (req, res) => {
    const { to, message } = req.body;
    
    if (!client.info) {
        return res.status(503).json({ success: false, message: 'WhatsApp client not authenticated' });
    }

    try {
        // Format number to WhatsApp ID (assuming Brazilian numbers for now)
        const chatId = to.includes('@c.us') ? to : `${to}@c.us`;
        await client.sendMessage(chatId, message);
        console.log(`[WhatsApp] Message sent to ${chatId}`);
        res.json({ success: true });
    } catch (error: any) {
        console.error('[WhatsApp] Send error:', error);
        res.status(500).json({ success: false, error: error.message });
    }
});

app.listen(port, () => {
    console.log(`🚀 [Server] WhatsApp Microservice listening on port ${port}`);
});
