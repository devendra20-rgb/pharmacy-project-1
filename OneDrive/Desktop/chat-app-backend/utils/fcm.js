import admin from "firebase-admin";
import fs from "fs";

const serviceAccountPath = process.env.FCM_SERVICE_ACCOUNT;

if (!serviceAccountPath) {
  throw new Error("❌ FCM_SERVICE_ACCOUNT env variable not set. Check your .env file");
}

if (!fs.existsSync(serviceAccountPath)) {
  throw new Error(`❌ FCM service account file not found at path: ${serviceAccountPath}`);
}

const serviceAccount = JSON.parse(fs.readFileSync(serviceAccountPath, "utf-8"));

if (!admin.apps.length) {
  admin.initializeApp({
    credential: admin.credential.cert(serviceAccount),
  });
}

export const sendToToken = async (token, payload) => {
  const message = {
    token,
    notification: { title: payload.title, body: payload.body },
    data: payload.data || {},
  };
  return admin.messaging().send(message);
};
