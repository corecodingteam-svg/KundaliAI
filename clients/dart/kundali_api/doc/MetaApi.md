# kundali_api.api.MetaApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**health**](MetaApi.md#health) | **GET** /v1/health | Health
[**version**](MetaApi.md#version) | **GET** /v1/version | Version


# **health**
> HealthResponse health(acceptLanguage)

Health

Liveness: the process is up and serving requests.

### Example
```dart
import 'package:kundali_api/api.dart';

final api_instance = MetaApi();
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.health(acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling MetaApi->health: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**HealthResponse**](HealthResponse.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **version**
> VersionResponse version(acceptLanguage)

Version

Engine, ruleset, template and model versions.

### Example
```dart
import 'package:kundali_api/api.dart';

final api_instance = MetaApi();
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.version(acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling MetaApi->version: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**VersionResponse**](VersionResponse.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

