//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

import 'package:kundali_api/api.dart';
import 'package:test/test.dart';


/// tests for AuthApi
void main() {
  // final instance = AuthApi();

  group('tests for AuthApi', () {
    // Change Password
    //
    // Change the password. Signs out every other device and returns new tokens for this one.
    //
    //Future<SessionResponse> changePassword(PasswordChangeIn passwordChangeIn, { String acceptLanguage }) async
    test('test changePassword', () async {
      // TODO
    });

    // Login
    //
    // Sign in. 401 ``invalid_credentials`` for a wrong email or password (the same answer either way).
    //
    //Future<SessionResponse> login(LoginIn loginIn, { String acceptLanguage }) async
    test('test login', () async {
      // TODO
    });

    // Logout
    //
    // Sign out on every device: all refresh tokens stop working (access tokens expire within 15 minutes).
    //
    //Future logout({ String acceptLanguage }) async
    test('test logout', () async {
      // TODO
    });

    // Refresh
    //
    // A new access + refresh token pair. 401 ``token_revoked`` after a sign-out or password change, ``token_expired`` after 30 days.
    //
    //Future<SessionResponse> refresh(RefreshIn refreshIn, { String acceptLanguage }) async
    test('test refresh', () async {
      // TODO
    });

    // Register
    //
    // Create an account with email and password (at least 10 characters) and sign in. 409 ``email_taken`` if the email already has an account.
    //
    //Future<SessionResponse> register(RegisterIn registerIn, { String acceptLanguage }) async
    test('test register', () async {
      // TODO
    });

  });
}
