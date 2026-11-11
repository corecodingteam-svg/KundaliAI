//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;


class DevicesApi {
  DevicesApi([ApiClient? apiClient]) : apiClient = apiClient ?? defaultApiClient;

  final ApiClient apiClient;

  /// Delete Device
  ///
  /// Unregister a device (sign-out or notifications off).
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] deviceId (required):
  ///   Device id
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> deleteDeviceWithHttpInfo(String deviceId, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/devices/{device_id}'
      .replaceAll('{device_id}', deviceId);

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

  /// Delete Device
  ///
  /// Unregister a device (sign-out or notifications off).
  ///
  /// Parameters:
  ///
  /// * [String] deviceId (required):
  ///   Device id
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<void> deleteDevice(String deviceId, { String? acceptLanguage, }) async {
    final response = await deleteDeviceWithHttpInfo(deviceId,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
  }

  /// List Devices
  ///
  /// Your registered devices (tokens are never returned).
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> listDevicesWithHttpInfo({ String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/devices';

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

  /// List Devices
  ///
  /// Your registered devices (tokens are never returned).
  ///
  /// Parameters:
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<DevicePageResponse?> listDevices({ String? acceptLanguage, }) async {
    final response = await listDevicesWithHttpInfo( acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'DevicePageResponse',) as DevicePageResponse;
    
    }
    return null;
  }

  /// Register Device
  ///
  /// Register (or refresh) a push token for daily horoscope notifications. The same token registered again updates the existing device.
  ///
  /// Note: This method returns the HTTP [Response].
  ///
  /// Parameters:
  ///
  /// * [DeviceIn] deviceIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<Response> registerDeviceWithHttpInfo(DeviceIn deviceIn, { String? acceptLanguage, }) async {
    // ignore: prefer_const_declarations
    final path = r'/v1/devices';

    // ignore: prefer_final_locals
    Object? postBody = deviceIn;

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

  /// Register Device
  ///
  /// Register (or refresh) a push token for daily horoscope notifications. The same token registered again updates the existing device.
  ///
  /// Parameters:
  ///
  /// * [DeviceIn] deviceIn (required):
  ///
  /// * [String] acceptLanguage:
  ///   Response language: en or hi (fallback en)
  Future<DeviceResponse?> registerDevice(DeviceIn deviceIn, { String? acceptLanguage, }) async {
    final response = await registerDeviceWithHttpInfo(deviceIn,  acceptLanguage: acceptLanguage, );
    if (response.statusCode >= HttpStatus.badRequest) {
      throw ApiException(response.statusCode, await _decodeBodyBytes(response));
    }
    // When a remote server returns no body with a status of 204, we shall not decode it.
    // At the time of writing this, `dart:convert` will throw an "Unexpected end of input"
    // FormatException when trying to decode an empty string.
    if (response.body.isNotEmpty && response.statusCode != HttpStatus.noContent) {
      return await apiClient.deserializeAsync(await _decodeBodyBytes(response), 'DeviceResponse',) as DeviceResponse;
    
    }
    return null;
  }
}
