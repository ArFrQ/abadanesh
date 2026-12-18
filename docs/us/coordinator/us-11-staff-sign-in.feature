@US-11 @R1 @Coordinator
Feature: US-11 Sign in with staff credentials
  As a Coordinator,
  I want to sign in with my registered email address and password,
  So that I can access and manage incoming reports.

  # See ../../arch/arch.md#current-authentication for the shared API contract.

  Scenario: Sign in with valid credentials
    Given an active account exists for the Coordinator
    When the client submits the Coordinator's email as "username" and the correct "password"
    And sends them as form data to POST /login/access-token
    Then the API returns a JWT in "access_token" and "bearer" in "token_type"
    And the client uses the JWT as a bearer token in the Authorization header for protected requests

  Scenario: Sign in with invalid credentials
    Given the Coordinator is signed out
    When the client submits an unregistered email or an incorrect password
    Then the API rejects the credentials
    And the Coordinator remains signed out

  @planned
  # Staff-area authorization is a product requirement beyond the shared login API.
  Scenario: Reporter account cannot use the staff area
    Given a Reporter is signed in
    When the Reporter tries to access the staff area
    Then the system shall deny access to the staff area
