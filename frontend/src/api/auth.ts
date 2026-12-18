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

export async function login(email: string, password: string): Promise<string> {
  const body = new URLSearchParams({ username: email, password });
  const { data } = await client.post<TokenResponse>("/login/access-token", body);
  return data.access_token;
}

export async function getMe(token?: string): Promise<User> {
  const { data } = await client.get<User>("/users/me", {
    headers: token ? { Authorization: `Bearer ${token}` } : undefined,
  });
  return data;
}
