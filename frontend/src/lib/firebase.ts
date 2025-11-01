import { initializeApp } from "firebase/app";
import { getAuth } from "firebase/auth";

const firebaseConfig = {
  apiKey: "AIzaSyD_6rT5aLA0Rb6ManehEue0tanRWHy0Rzo",
  authDomain: "learning-analytics-2ad64.firebaseapp.com",
  projectId: "learning-analytics-2ad64",
  storageBucket: "learning-analytics-2ad64.firebasestorage.app",
  messagingSenderId: "693825273077",
  appId: "1:693825273077:web:e2e842c1a4a13c10d759bc"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);

// Initialize Firebase Authentication and get a reference to the service
export const auth = getAuth(app);
export default app;

