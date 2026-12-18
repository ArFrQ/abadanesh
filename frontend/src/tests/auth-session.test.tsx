import { act, cleanup, renderHook, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import client from "../api/client";
import type { User } from "../api/auth";
import { AuthProvider, useAuth } from "../auth/AuthContext";
import { getToken } from "../auth/tokenStorage";

const profile: User = {
  id: 1,
  email: "reporter@example.com",
  first_name: null,
  last_name: null,
  full_name: null,
  role: "user",
  is_active: true,
};

const defaultAdapter = client.defaults.adapter;
const fetchProfile = vi.fn<(authorization: unknown) => Promise<User>>();

beforeEach(() => {
  localStorage.clear();
  fetchProfile.mockReset();
  client.defaults.adapter = async (config) => {
    let data;
    if (config.method === "post" && config.url === "/login/access-token") {
      expect(config.headers.getContentType()).toContain("application/x-www-form-urlencoded");
      const form = new URLSearchParams(config.data);
      expect(form.get("username")).toBe(profile.email);
      expect(form.get("password")).toBe("example-password");
      data = { access_token: "new-token", token_type: "bearer" };
    } else if (config.method === "get" && config.url === "/users/me") {
      data = await fetchProfile(config.headers.get("Authorization"));
    } else {
      throw new Error(`Unexpected request to ${config.url}`);
    }

    return { data, status: 200, statusText: "OK", headers: {}, config };
  };
});

afterEach(() => {
  cleanup();
  client.defaults.adapter = defaultAdapter;
  localStorage.clear();
});

it("uses the new bearer token and stores it after loading the profile", async () => {
  fetchProfile.mockImplementation(async (authorization) => {
    expect(authorization).toBe("Bearer new-token");
    expect(getToken()).toBeNull();
    return profile;
  });
  const { result } = renderHook(useAuth, { wrapper: AuthProvider });

  await act(() => result.current.login(profile.email, "example-password"));

  expect(result.current.user).toEqual(profile);
  expect(getToken()).toBe("new-token");
});

it("leaves the session signed out when fetching the profile fails", async () => {
  const error = new Error("Profile request failed");
  fetchProfile.mockRejectedValue(error);
  const { result } = renderHook(useAuth, { wrapper: AuthProvider });

  await act(async () => {
    await expect(result.current.login(profile.email, "example-password")).rejects.toBe(error);
  });

  expect(result.current.user).toBeNull();
  expect(getToken()).toBeNull();
});

it("preserves the current session when signing in again fails", async () => {
  localStorage.setItem("access_token", "stored-token");
  fetchProfile.mockResolvedValueOnce(profile);
  const { result } = renderHook(useAuth, { wrapper: AuthProvider });
  await waitFor(() => expect(result.current.user).toEqual(profile));
  expect(fetchProfile).toHaveBeenLastCalledWith("Bearer stored-token");

  const error = new Error("Profile request failed");
  fetchProfile.mockRejectedValueOnce(error);
  await act(async () => {
    await expect(result.current.login(profile.email, "example-password")).rejects.toBe(error);
  });

  expect(fetchProfile).toHaveBeenLastCalledWith("Bearer new-token");
  expect(result.current.user).toEqual(profile);
  expect(getToken()).toBe("stored-token");
});

it("keeps the user signed out when a pending login finishes after logout", async () => {
  const { result } = renderHook(useAuth, { wrapper: AuthProvider });
  fetchProfile.mockImplementation(async () => {
    result.current.logout();
    return profile;
  });

  await act(() => result.current.login(profile.email, "example-password"));

  expect(result.current.user).toBeNull();
  expect(getToken()).toBeNull();
});
