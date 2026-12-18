Feature: US-03 Sign in with email and password
  As a Reporter,
  I want to sign in with my registered email address and password,
  So that I can access my Abadanesh account.

  # See ../../arch/arch.md#current-authentication for the shared API contract.

  Scenario: Sign in with valid credentials
    Given an active account exists for the Reporter
    When the client submits the Reporter's email as "username" and the correct "password"
    And sends them as form data to POST /login/access-token
    Then the API returns a JWT in "access_token" and "bearer" in "token_type"
    When the client sends the token in the Authorization header using the Bearer scheme
    And requests GET /users/me
    Then the API returns the authenticated user's profile

  Scenario: Sign in with an incorrect email or password
    Given the Reporter is signed out
    When the client submits an unregistered email or an incorrect password
    Then the API rejects the credentials
    And the Reporter remains signed out

  Scenario: Sign in with an inactive account
    Given the Reporter's account is inactive
    When the client submits the correct email and password
    Then the API rejects the sign-in
    And the Reporter remains signed out
