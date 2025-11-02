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
  // CRITICAL: This MUST succeed to ensure p_id is assigned immediately on signup
  const syncUserToDB = async (user: User, retries: number = 3): Promise<void> => {
    for (let attempt = 1; attempt <= retries; attempt++) {
      try {
        console.log(`[Attempt ${attempt}/${retries}] Syncing user to database:`, {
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
        
        console.log("✅ User synced successfully:", result);
        
        // CRITICAL: Verify p_id was assigned
        if (!result.user?.student_id) {
          throw new Error("User synced but p_id (student_id) was not assigned!");
        }
        
        setDbUser(result.user);
        return; // Success - exit retry loop
      } catch (error) {
        console.error(`❌ Sync attempt ${attempt}/${retries} failed:`, error);
        if (error instanceof Error) {
          console.error("Error details:", error.message);
        }
        
        // If this was the last attempt, throw the error so caller knows sync failed
        if (attempt === retries) {
          console.error("❌ All sync attempts failed! User will not have p_id assigned.");
          throw error; // Re-throw on final attempt
        }
        
        // Wait before retrying (exponential backoff)
        await new Promise(resolve => setTimeout(resolve, 1000 * attempt));
      }
    }
  };

  // Fetch user from database
  const fetchUserFromDB = async (firebaseUser: User) => {
    const firebaseUid = firebaseUser.uid;
    try {
      const user = await api.getCurrentUser(firebaseUid);
      
      // Verify user has p_id - if not, try to assign it
      if (!user.student_id) {
        console.warn("⚠️ User found but missing p_id, attempting sync...");
        await syncUserToDB(firebaseUser);
        // Re-fetch after sync
        const updatedUser = await api.getCurrentUser(firebaseUid);
        setDbUser(updatedUser);
      } else {
        setDbUser(user);
      }
    } catch (error) {
      console.error("Failed to fetch user from database:", error);
      // Try to sync if user doesn't exist - this is CRITICAL for new users
      console.log("⚠️ User not found in DB (404), attempting sync to create user with p_id...");
      try {
        await syncUserToDB(firebaseUser);
        // After successful sync, fetch the user again
        const syncedUser = await api.getCurrentUser(firebaseUid);
        setDbUser(syncedUser);
        console.log("✅ User synced successfully, p_id assigned:", syncedUser.student_id);
      } catch (syncError) {
        console.error("❌ CRITICAL: Failed to sync user after fetch failed:", syncError);
        // Log the full error for debugging
        if (syncError instanceof Error) {
          console.error("Sync error details:", syncError.message);
          console.error("Stack:", syncError.stack);
        }
        // Don't set dbUser to null - let it retry on next auth state change
      }
    }
  };

  function signup(email: string, password: string) {
    return createUserWithEmailAndPassword(auth, email, password).then(async (userCredential) => {
      // CRITICAL: Sync user to database IMMEDIATELY after Firebase signup
      // This ensures p_id is assigned right away, not later
      try {
        await syncUserToDB(userCredential.user);
        console.log("✅ Signup complete - user synced with p_id assigned");
      } catch (error) {
        console.error("❌ CRITICAL: Failed to sync user after signup:", error);
        // Still allow signup to proceed, but log the critical error
        // User can try again on next login
        throw new Error("Account created but database sync failed. Please try logging in again.");
      }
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
            // Fetch or sync user from/to database
            // CRITICAL: This must happen to ensure p_id is assigned
            // Pass the user object directly instead of relying on state
            try {
              await fetchUserFromDB(user);
            } catch (error) {
              // fetchUserFromDB already handles sync internally, but if it still fails:
              console.error("❌ CRITICAL: Both fetch and sync failed in auth state change:", error);
              // Try one more direct sync attempt
              try {
                console.log("🔄 Last attempt: direct sync...");
                await syncUserToDB(user);
                // After sync, try to fetch again
                const syncedUser = await api.getCurrentUser(user.uid);
                setDbUser(syncedUser);
                console.log("✅ Direct sync succeeded, p_id:", syncedUser.student_id);
              } catch (finalError) {
                console.error("❌ All attempts failed. Check backend logs and network:", finalError);
              }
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
