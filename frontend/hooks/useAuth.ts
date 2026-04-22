/**
 * useAuth Hook - DO NOT MODIFY
 * 
 * Provides authentication state and methods.
 */

import { useState, useEffect } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';

const API_BASE_URL = process.env.EXPO_PUBLIC_API_URL || 'http://localhost:8000/api';

interface AuthState {
  isAuthenticated: boolean;
  userId: string | null;
  loading: boolean;
}

export function useAuth() {
  const [state, setState] = useState<AuthState>({
    isAuthenticated: false,
    userId: null,
    loading: true,
  });

  useEffect(() => {
    checkAuth();
  }, []);

  const checkAuth = async () => {
    const token = await AsyncStorage.getItem('access_token');
    const userId = await AsyncStorage.getItem('user_id');
    setState({
      isAuthenticated: !!token,
      userId,
      loading: false,
    });
  };

  const login = async (email: string, password: string) => {
    const response = await fetch(`${API_BASE_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });

    if (!response.ok) throw new Error('Login failed');

    const { access_token, user_id } = await response.json();
    await AsyncStorage.setItem('access_token', access_token);
    await AsyncStorage.setItem('user_id', user_id);
    
    setState({ isAuthenticated: true, userId: user_id, loading: false });
  };

  const signup = async (email: string, password: string, fullName: string) => {
    const response = await fetch(`${API_BASE_URL}/auth/signup`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password, full_name: fullName }),
    });

    if (!response.ok) throw new Error('Signup failed');

    const { access_token, user_id } = await response.json();
    await AsyncStorage.setItem('access_token', access_token);
    await AsyncStorage.setItem('user_id', user_id);
    
    setState({ isAuthenticated: true, userId: user_id, loading: false });
  };

  const logout = async () => {
    await AsyncStorage.removeItem('access_token');
    await AsyncStorage.removeItem('user_id');
    setState({ isAuthenticated: false, userId: null, loading: false });
  };

  return { ...state, login, signup, logout };
}
