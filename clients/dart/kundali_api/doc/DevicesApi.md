# kundali_api.api.DevicesApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**deleteDevice**](DevicesApi.md#deletedevice) | **DELETE** /v1/devices/{device_id} | Delete Device
[**listDevices**](DevicesApi.md#listdevices) | **GET** /v1/devices | List Devices
[**registerDevice**](DevicesApi.md#registerdevice) | **POST** /v1/devices | Register Device


# **deleteDevice**
> deleteDevice(deviceId, acceptLanguage)

Delete Device

Unregister a device (sign-out or notifications off).

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = DevicesApi();
final deviceId = f4a5b6c7-d8e9-4f0a-9b1c-2d3e4f5a6b7c; // String | Device id
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    api_instance.deleteDevice(deviceId, acceptLanguage);
} catch (e) {
    print('Exception when calling DevicesApi->deleteDevice: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **deviceId** | **String**| Device id | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

void (empty response body)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **listDevices**
> DevicePageResponse listDevices(acceptLanguage)

List Devices

Your registered devices (tokens are never returned).

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = DevicesApi();
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.listDevices(acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling DevicesApi->listDevices: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**DevicePageResponse**](DevicePageResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **registerDevice**
> DeviceResponse registerDevice(deviceIn, acceptLanguage)

Register Device

Register (or refresh) a push token for daily horoscope notifications. The same token registered again updates the existing device.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = DevicesApi();
final deviceIn = DeviceIn(); // DeviceIn | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.registerDevice(deviceIn, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling DevicesApi->registerDevice: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **deviceIn** | [**DeviceIn**](DeviceIn.md)|  | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**DeviceResponse**](DeviceResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

