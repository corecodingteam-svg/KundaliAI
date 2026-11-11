//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;


class AccountApi {
  AccountApi([ApiClient? apiClient]) : apiClient = apiClient ?? defaultApiClient;

  final ApiClient apiClient;

  /// Accept Privacy Notice
  ///
  /// Record that the user accepted this privacy-notice version (sign-up, and again when the notice changes). Audit-logged.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [PrivacyAcceptIn] privacyAcceptIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> acceptPrivacyNoticeWithHttpInfo(PrivacyAcceptIn privacyAcceptIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/me/privacy';

    // ignore: prefer_final_locals
    Object? postBody = privacyAcceptIn;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (acceptLanguage != null) {
      headerParams[r'Accept-Language'] = parameterToString(acceptLanguage);
    }

    const contentTypes = <String>['application/json'];


    return apiClient.invokeAPI(
      path,
      'PUT',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Accept Privacy Notice
  ///
  /// Record that the user accepted this privacy-notice version (sign-up, and again when the notice changes). Audit-logged.
  ///
  /// Parameters:
  ///
  /// * [PrivacyAcceptIn] privacyAcceptIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<MeResponse?> acceptPrivacyNotice(PrivacyAcceptIn privacyAcceptIn, { String? acceptLanguage, }) async {
    final response = await acceptPrivacyNoticeWithHttpInfo(privacyAcceptIn,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'MeResponse',) as MeResponse;
    
    }
    return null;
  }

  /// Delete My Account
  ///
  /// Delete your account and all your data now (hard delete). You are removed from all later training runs; encrypted backups expire by ``backups_purged_by``. If ``firebase_user_deleted`` is false, the app also deletes the Firebase account (``user.delete()``).
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> deleteMyAccountWithHttpInfo({ String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/me';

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
      'DELETE',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Delete My Account
  ///
  /// Delete your account and all your data now (hard delete). You are removed from all later training runs; encrypted backups expire by ``backups_purged_by``. If ``firebase_user_deleted`` is false, the app also deletes the Firebase account (``user.delete()``).
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<DeletionResponse?> deleteMyAccount({ String? acceptLanguage, }) async {
    final response = await deleteMyAccountWithHttpInfo( acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'DeletionResponse',) as DeletionResponse;
    
    }
    return null;
  }

  /// Export My Data
  ///
  /// Everything stored about you as one JSON document: account, profiles (decrypted), events, predictions, check-ins, questions, reactions, devices (no tokens), consent and its history.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> exportMyDataWithHttpInfo({ String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/me/export';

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
      'GET',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Export My Data
  ///
  /// Everything stored about you as one JSON document: account, profiles (decrypted), events, predictions, check-ins, questions, reactions, devices (no tokens), consent and its history.
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<DataExportResponse?> exportMyData({ String? acceptLanguage, }) async {
    final response = await exportMyDataWithHttpInfo( acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'DataExportResponse',) as DataExportResponse;
    
    }
    return null;
  }

  /// Get Consent
  ///
  /// Your training-consent decision (404 until you have made one).
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getConsentWithHttpInfo({ String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/me/consent';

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
      'GET',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Get Consent
  ///
  /// Your training-consent decision (404 until you have made one).
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<ConsentResponse?> getConsent({ String? acceptLanguage, }) async {
    final response = await getConsentWithHttpInfo( acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'ConsentResponse',) as ConsentResponse;
    
    }
    return null;
  }

  /// Get Me
  ///
  /// The signed-in account: internal id, role (from the Firebase ``role`` claim), consent and privacy-notice state. Creates the account on the first call.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getMeWithHttpInfo({ String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/me';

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
      'GET',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Get Me
  ///
  /// The signed-in account: internal id, role (from the Firebase ``role`` claim), consent and privacy-notice state. Creates the account on the first call.
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<MeResponse?> getMe({ String? acceptLanguage, }) async {
    final response = await getMeWithHttpInfo( acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'MeResponse',) as MeResponse;
    
    }
    return null;
  }

  /// Get Notices
  ///
  /// Current privacy notice and training-consent notice (versioned, in the request language), the grievance contact and the deletion period. Public: show it before sign-up.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> getNoticesWithHttpInfo({ String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/notices';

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
      'GET',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Get Notices
  ///
  /// Current privacy notice and training-consent notice (versioned, in the request language), the grievance contact and the deletion period. Public: show it before sign-up.
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<NoticesResponse?> getNotices({ String? acceptLanguage, }) async {
    final response = await getNoticesWithHttpInfo( acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'NoticesResponse',) as NoticesResponse;
    
    }
    return null;
  }

  /// Update Consent
  ///
  /// Grant or withdraw consent to use your data (without your name, place rounded to the district) to improve predictions. Separate from using the app; audit-logged. Withdrawal excludes you from the next and every later training run.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [ConsentIn] consentIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> updateConsentWithHttpInfo(ConsentIn consentIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/me/consent';

    // ignore: prefer_final_locals
    Object? postBody = consentIn;

    final queryParams = <QueryParam>[];
    final headerParams = <String, String>{};
    final formParams = <String, String>{};

    if (acceptLanguage != null) {
      headerParams[r'Accept-Language'] = parameterToString(acceptLanguage);
    }

    const contentTypes = <String>['application/json'];


    return apiClient.invokeAPI(
      path,
      'PUT',
      queryParams,
      postBody,
      headerParams,
      formParams,
      contentTypes.isEmpty ? null : contentTypes.first,
    );
  }

  /// Update Consent
  ///
  /// Grant or withdraw consent to use your data (without your name, place rounded to the district) to improve predictions. Separate from using the app; audit-logged. Withdrawal excludes you from the next and every later training run.
  ///
  /// Parameters:
  ///
  /// * [ConsentIn] consentIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<ConsentResponse?> updateConsent(ConsentIn consentIn, { String? acceptLanguage, }) async {
    final response = await updateConsentWithHttpInfo(consentIn,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'ConsentResponse',) as ConsentResponse;
    
    }
    return null;
  }
}
