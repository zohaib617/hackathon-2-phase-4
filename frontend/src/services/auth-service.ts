/**
 * Authentication service for the AI Chatbot Integration feature.
 *
 * Handles authentication-related operations and manages user sessions.
 */

 import { authClient } from '../lib/auth';

class AuthService {
  /**
   * Sign in a user with the provided credentials.
   *
   * @param credentials - User credentials for signing in
   * @returns Promise resolving to sign-in result
   */
  async signIn(credentials: { email: string; password: string }) {
    try {
      const result = await authClient.signIn.email({
        email: credentials.email,
        password: credentials.password,
      });

      return result;
    } catch (error) {
      console.error('Sign in error:', error);
      throw error;
    }
  }

  /**
   * Sign out the current user.
   *
   * @returns Promise resolving when sign-out is complete
   */
  async signOut() {
    try {
      await authClient.signOut();
    } catch (error) {
      console.error('Sign out error:', error);
      throw error;
    }
  }

  /**
   * Get the current user session.
   *
   * @returns Promise resolving to current user session data
   */
  async getSession() {
    return await authClient.getSession();
  }

  /**
   * Check if a user is currently authenticated.
   *
   * @returns Promise resolving to boolean indicating authentication status
   */
  async isAuthenticated(): Promise<boolean> {
    const session = await this.getSession();
    return !!session?.data?.user;
  }

  /**
   * Get the current user's ID.
   *
   * @returns Promise resolving to user ID if authenticated, null otherwise
   */
  async getCurrentUserId(): Promise<string | null> {
    const session = await this.getSession();
    return session?.data?.user?.id || null;
  }

  /**
   * Get the current user's token.
   *
   * @returns User token if available, null otherwise
   */
  getCurrentUserToken(): string | null {
    // In better-auth, tokens are typically managed automatically
    // The API client handles adding the token to requests
    return localStorage.getItem('auth_token');
  }
}

// Create a singleton instance
const authService = new AuthService();

export default authService;