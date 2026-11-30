//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;


class AuthApi {
  AuthApi([ApiClient? apiClient]) : apiClient = apiClient ?? defaultApiClient;

  final ApiClient apiClient;

  /// Change Password
  ///
  /// Change the password. Signs out every other device and returns new tokens for this one.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [PasswordChangeIn] passwordChangeIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> changePasswordWithHttpInfo(PasswordChangeIn passwordChangeIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/auth/password';

    // ignore: prefer_final_locals
    Object? postBody = passwordChangeIn;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (acceptLanguage != null) {
      headerParams[r'Accept-Language'] = parameterToString(acceptLanguage);
    }

    const contentTypes = <String>['application/json'];


    return apiClient.invokeAPI(
      path,
      'POST',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Change Password
  ///
  /// Change the password. Signs out every other device and returns new tokens for this one.
  ///
  /// Parameters:
  ///
  /// * [PasswordChangeIn] passwordChangeIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<SessionResponse?> changePassword(PasswordChangeIn passwordChangeIn, { String? acceptLanguage, }) async {
    final response = await changePasswordWithHttpInfo(passwordChangeIn,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'SessionResponse',) as SessionResponse;
    
    }
    return null;
  }

  /// Login
  ///
  /// Sign in. 401 ``invalid_credentials`` for a wrong email or password (the same answer either way).
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [LoginIn] loginIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> loginWithHttpInfo(LoginIn loginIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/auth/login';

    // ignore: prefer_final_locals
    Object? postBody = loginIn;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (acceptLanguage != null) {
      headerParams[r'Accept-Language'] = parameterToString(acceptLanguage);
    }

    const contentTypes = <String>['application/json'];


    return apiClient.invokeAPI(
      path,
      'POST',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Login
  ///
  /// Sign in. 401 ``invalid_credentials`` for a wrong email or password (the same answer either way).
  ///
  /// Parameters:
  ///
  /// * [LoginIn] loginIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<SessionResponse?> login(LoginIn loginIn, { String? acceptLanguage, }) async {
    final response = await loginWithHttpInfo(loginIn,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'SessionResponse',) as SessionResponse;
    
    }
    return null;
  }

  /// Logout
  ///
  /// Sign out on every device: all refresh tokens stop working (access tokens expire within 15 minutes).
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> logoutWithHttpInfo({ String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/auth/logout';

    // ignore: prefer_final_locals
    Object? postBody;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (acceptLanguage != null) {
      headerParams[r'Accept-Language'] = parameterToString(acceptLanguage);
    }

    const contentTypes = <String>[];


    return apiClient.invokeAPI(
      path,
      'POST',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Logout
  ///
  /// Sign out on every device: all refresh tokens stop working (access tokens expire within 15 minutes).
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<void> logout({ String? acceptLanguage, }) async {
    final response = await logoutWithHttpInfo( acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
  }

  /// Refresh
  ///
  /// A new access + refresh token pair. 401 ``token_revoked`` after a sign-out or password change, ``token_expired`` after 30 days.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [RefreshIn] refreshIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> refreshWithHttpInfo(RefreshIn refreshIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/auth/refresh';

    // ignore: prefer_final_locals
    Object? postBody = refreshIn;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (acceptLanguage != null) {
      headerParams[r'Accept-Language'] = parameterToString(acceptLanguage);
    }

    const contentTypes = <String>['application/json'];


    return apiClient.invokeAPI(
      path,
      'POST',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Refresh
  ///
  /// A new access + refresh token pair. 401 ``token_revoked`` after a sign-out or password change, ``token_expired`` after 30 days.
  ///
  /// Parameters:
  ///
  /// * [RefreshIn] refreshIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<SessionResponse?> refresh(RefreshIn refreshIn, { String? acceptLanguage, }) async {
    final response = await refreshWithHttpInfo(refreshIn,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'SessionResponse',) as SessionResponse;
    
    }
    return null;
  }

  /// Register
  ///
  /// Create an account with email and password (at least 10 characters) and sign in. 409 ``email_taken`` if the email already has an account.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [RegisterIn] registerIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> registerWithHttpInfo(RegisterIn registerIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/auth/register';

    // ignore: prefer_final_locals
    Object? postBody = registerIn;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (acceptLanguage != null) {
      headerParams[r'Accept-Language'] = parameterToString(acceptLanguage);
    }

    const contentTypes = <String>['application/json'];


    return apiClient.invokeAPI(
      path,
      'POST',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Register
  ///
  /// Create an account with email and password (at least 10 characters) and sign in. 409 ``email_taken`` if the email already has an account.
  ///
  /// Parameters:
  ///
  /// * [RegisterIn] registerIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<SessionResponse?> register(RegisterIn registerIn, { String? acceptLanguage, }) async {
    final response = await registerWithHttpInfo(registerIn,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'SessionResponse',) as SessionResponse;
    
    }
    return null;
  }
}
