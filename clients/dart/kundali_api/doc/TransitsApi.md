# kundali_api.api.TransitsApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**getTransits**](TransitsApi.md#gettransits) | **GET** /v1/profiles/{profile_id}/transits | Get Transits


# **getTransits**
> TransitsResponse getTransits(profileId, date, acceptLanguage)

Get Transits

Gochar from Lagna and Moon, Sade Sati and Dhaiya on a date.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = TransitsApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final date = 2013-10-20; // DateTime | Default: today (IST); noon IST is used
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getTransits(profileId, date, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling TransitsApi->getTransits: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **date** | **DateTime**| Default: today (IST); noon IST is used | [optional] 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**TransitsResponse**](TransitsResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

