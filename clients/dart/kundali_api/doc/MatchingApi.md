# kundali_api.api.MatchingApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**matchProfiles**](MatchingApi.md#matchprofiles) | **POST** /v1/matching | Match Profiles


# **matchProfiles**
> MatchingResponse matchProfiles(matchingIn, acceptLanguage)

Match Profiles

Ashtakoota Guna Milan (36 points, with the standard exceptions) and the Manglik check for two of your profiles, with text in the request language and the guidance disclaimer.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = MatchingApi();
final matchingIn = MatchingIn(); // MatchingIn | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.matchProfiles(matchingIn, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling MatchingApi->matchProfiles: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **matchingIn** | [**MatchingIn**](MatchingIn.md)|  | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**MatchingResponse**](MatchingResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

