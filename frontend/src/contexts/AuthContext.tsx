import { createContext, useContext, useEffect, useState, ReactNode } from "react";
import {
  User,
  signInWithEmailAndPassword,
  createUserWithEmailAndPassword,
  signOut,
  onAuthStateChanged,
} from "firebase/auth";
import { auth } from "../lib/firebase";
import * as api from "../lib/api";

interface AuthContextType {
  currentUser: User | null;
  login: (email: string, password: string) => Promise<void>;
  signup: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  loading: boolean;
  dbUser: any | null;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}

interface AuthProviderProps {
  children: ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [dbUser, setDbUser] = useState<any | null>(null);
  const [loading, setLoading] = useState(true);

  // Sync user to database after Firebase auth - captures ALL Firebase user data
  const syncUserToDB = async (user: User) => {
    try {
      console.log("Syncing user to database:", {
        uid: user.uid,
        email: user.email,
        displayName: user.displayName,
        photoURL: user.photoURL,
        emailVerified: user.emailVerified,
      });

      const result = await api.syncUser(
        user.uid,
        user.email || "",
        user.displayName || undefined,
        user.photoURL || undefined,
        user.emailVerified || false
      );
      
      console.log("User synced successfully:", result);
      setDbUser(result.user);
    } catch (error) {
      console.error("Failed to sync user to database:", error);
      // Don't block auth if DB sync fails - but log it clearly
      if (error instanceof Error) {
        console.error("Error details:", error.message);
      }
    }
  };

  // Fetch user from database
  const fetchUserFromDB = async (firebaseUid: string) => {
    try {
      const user = await api.getCurrentUser(firebaseUid);
      setDbUser(user);
    } catch (error) {
      console.error("Failed to fetch user from database:", error);
      // Try to sync if user doesn't exist
      if (currentUser) {
        await syncUserToDB(currentUser);
      }
    }
  };

  function signup(email: string, password: string) {
    return createUserWithEmailAndPassword(auth, email, password).then(async (userCredential) => {
      // Sync user to database after Firebase signup - captures all Firebase data
      await syncUserToDB(userCredential.user);
    });
  }

  function login(email: string, password: string) {
    return signInWithEmailAndPassword(auth, email, password).then(async (userCredential) => {
      // Sync user to database after Firebase login - updates last_login_at and any changed data
      await syncUserToDB(userCredential.user);
    });
  }

  function logout() {
    return signOut(auth).then(() => {
      setDbUser(null);
    });
  }

  useEffect(() => {
    try {
      const unsubscribe = onAuthStateChanged(
        auth,
        async (user) => {
          setCurrentUser(user);
          if (user) {
            // Fetch or sync user from/to database (non-blocking)
            try {
              await fetchUserFromDB(user.uid);
            } catch (error) {
              // If fetch fails, try to sync
              console.log("Fetch failed, attempting sync...");
              await syncUserToDB(user);
            }
          } else {
            setDbUser(null);
          }
          setLoading(false);
        },
        (error) => {
          console.error("Auth state change error:", error);
          setCurrentUser(null);
          setDbUser(null);
          setLoading(false);
        }
      );

      return unsubscribe;
    } catch (error) {
      console.error("Failed to set up auth listener:", error);
      setLoading(false);
    }
  }, []);

  const value = {
    currentUser,
    login,
    signup,
    logout,
    loading,
    dbUser,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
