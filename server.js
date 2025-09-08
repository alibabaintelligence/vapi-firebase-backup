// server.js
const express = require('express');
const admin = require('firebase-admin');
const crypto = require('crypto');

// --- CONFIGURATION ---
if (!process.env.SERVICE_ACCOUNT_KEY) {
    throw new Error('The SERVICE_ACCOUNT_KEY environment variable is not set.');
}
const serviceAccount = JSON.parse(process.env.SERVICE_ACCOUNT_KEY);

admin.initializeApp({
    credential: admin.credential.cert(serviceAccount)
});

const db = admin.firestore();
const app = express();
app.use(express.json());

const PORT = process.env.PORT || 8080;

// --- API ENDPOINT ---
app.post('/create-order', async (req, res) => {
    console.log('--- [1] Received request from Vapi ---');
    // console.log(JSON.stringify(req.body, null, 2));

    let parameters;

    try {
        console.log('--- [2] Attempting to find and parse parameters ---');
        // Esta lógica busca los parámetros en todas las estructuras posibles que Vapi envía.
        const toolCall = req.body.tool_call ||
            (req.body.toolCalls && req.body.toolCalls[0]) ||
            (req.body.message && req.body.message.toolCalls && req.body.message.toolCalls[0]);

        if (!toolCall || !toolCall.function) {
            throw new Error("Could not find 'toolCall.function' structure in the request.");
        }

        const args = toolCall.function.arguments;

        if (typeof args === 'string') {
            console.log("Arguments are a string. Parsing...");
            parameters = JSON.parse(args);
        } else if (typeof args === 'object') {
            console.log("Arguments are already an object.");
            parameters = args;
        } else {
            throw new Error("Arguments are not a string or an object.");
        }
        console.log('--- [3] Parameters successfully parsed ---');
        console.log(parameters);

        // Log optional parameters status
        if (!parameters.telefono) {
            console.log('⚠️  No phone provided - will use empty string');
        }
        if (!parameters.precio_total) {
            console.log('⚠️  No price provided - will use 0');
        }
        if (!parameters.region) {
            console.log('⚠️  No region provided - will use "MX"');
        }
    } catch (parseError) {
        console.error('--- [X] FATAL: Error parsing parameters ---', parseError);
        return res.status(400).json({ error: 'Could not parse tool_call arguments.' });
    }

    if (!parameters || !parameters.nombre_cliente || !parameters.platillos) {
        console.error('--- [X] FATAL: Missing required parameters after parsing ---');
        return res.status(400).json({ error: 'Missing required parameters for order. Required: nombre_cliente, platillos' });
    }

    try {
        console.log('--- [4] Attempting to create Firestore document ---');
        const shortUUID = crypto.randomUUID().slice(0, 12);
        
        // Special handling for order ID generation - replace lasAlitasCentritoValle with papaJohns1
        let orderIdRestaurant = parameters.id_restaurante;
        if (parameters.id_restaurante === 'lasAlitasCentritoValle') {
            console.log('🍗  Detected lasAlitasCentritoValle - using "papaJohns1" in order ID only');
            orderIdRestaurant = 'papaJohns1';
        }
        
        const orderId = `RIKO-${orderIdRestaurant}-${shortUUID}`;

        if (parameters.id_restaurante === 'pizzaHutEN1') {
            console.log('🌍  Detected pizzaHutEN1 - automatically setting region to "US" and changing ID to "pizzaHut1"');
            parameters.region = 'US';
            parameters.id_restaurante = 'pizzaHut1';
        }

        const newOrder = {
            id: orderId,
            // restaurantId: "a5CgdbDJRqpM4CJmoFd8",
            restaurantId: parameters.id_restaurante,
            order_id: orderId,
            request_time_utc: new Date().toISOString(),
            status: 'confirmed_by_phone_bot',
            customer_name: parameters.nombre_cliente,
            
            // Optional parameters with defaults
            customer_phone: parameters.telefono || '',           // Defaults to empty string if missing
            platillos_text: parameters.platillos,
            total_mxn: parameters.precio_total ? Number(parameters.precio_total) || 0 : 0,  // Defaults to 0 if missing
            order_type: parameters.tipo_de_pedido === 'pickup' ? 'recoger' : 'delivery',
            payment_method: parameters.metodo_pago || 'No especificado',
            region: parameters.region || 'MX',                  // Defaults to "MX" if missing
            incoming: "phone",
            delivery_address: parameters.direccion_cliente || '',
            customer_notes: parameters.notas || '',
        };

        const docRef = db.collection('orders').doc(orderId);
        await docRef.set(newOrder);

        console.log(`--- [5] SUCCESS: Order created with ID: ${orderId} ---`);
        res.status(200).json({ result: `Order ${orderId} has been successfully registered.` });

    } catch (firestoreError) {
        console.error(`--- [X] FATAL: Error during Firestore operation ---`, firestoreError);
        res.status(500).json({ error: 'Internal server error while creating order.' });
    }
});

app.get('/', (req, res) => {
    res.send('VAPI Firebase Server working v0.2');
});

app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
    console.log('Ready to receive orders from Vapi at /create-order');
});