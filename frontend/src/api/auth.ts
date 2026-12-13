import client from "./client";

export interface TokenResponse {
  access_token: string;
}

export interface User {
  id: number;
  email: string;
  first_name: string | null;
  last_name: string | null;
  full_name: string | null;
  role: string; // e.g. "super_admin"
  is_active: boolean;
}

export async function login(username: string, password: string): Promise<string> {
  // The backend expects form data, not JSON
  const body = new URLSearchParams({ username, password });
  const { data } = await client.post<TokenResponse>("/login/access-token", body);
  return data.access_token;
}

export async function getMe(): Promise<User> {
  const { data } = await client.get<User>("/users/me");
  return data;
}