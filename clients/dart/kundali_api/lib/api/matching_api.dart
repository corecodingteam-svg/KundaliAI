//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;


class MatchingApi {
  MatchingApi([ApiClient? apiClient]) : apiClient = apiClient ?? defaultApiClient;

  final ApiClient apiClient;

  /// Match Profiles
  ///
  /// Ashtakoota Guna Milan (36 points, with the standard exceptions) and the Manglik check for two of your profiles, with text in the request language and the guidance disclaimer.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [MatchingIn] matchingIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> matchProfilesWithHttpInfo(MatchingIn matchingIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/matching';

    // ignore: prefer_final_locals
    Object? postBody = matchingIn;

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

  /// Match Profiles
  ///
  /// Ashtakoota Guna Milan (36 points, with the standard exceptions) and the Manglik check for two of your profiles, with text in the request language and the guidance disclaimer.
  ///
  /// Parameters:
  ///
  /// * [MatchingIn] matchingIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<MatchingResponse?> matchProfiles(MatchingIn matchingIn, { String? acceptLanguage, }) async {
    final response = await matchProfilesWithHttpInfo(matchingIn,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'MatchingResponse',) as MatchingResponse;
    
    }
    return null;
  }
}
