# kundali_api.api.AccountApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**acceptPrivacyNotice**](AccountApi.md#acceptprivacynotice) | **PUT** /v1/me/privacy | Accept Privacy Notice
[**deleteMyAccount**](AccountApi.md#deletemyaccount) | **DELETE** /v1/me | Delete My Account
[**exportMyData**](AccountApi.md#exportmydata) | **GET** /v1/me/export | Export My Data
[**getConsent**](AccountApi.md#getconsent) | **GET** /v1/me/consent | Get Consent
[**getMe**](AccountApi.md#getme) | **GET** /v1/me | Get Me
[**getNotices**](AccountApi.md#getnotices) | **GET** /v1/notices | Get Notices
[**updateConsent**](AccountApi.md#updateconsent) | **PUT** /v1/me/consent | Update Consent


# **acceptPrivacyNotice**
> MeResponse acceptPrivacyNotice(privacyAcceptIn, acceptLanguage)

Accept Privacy Notice

Record that the user accepted this privacy-notice version (sign-up, and again when the notice changes). Audit-logged.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = AccountApi();
final privacyAcceptIn = PrivacyAcceptIn(); // PrivacyAcceptIn | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.acceptPrivacyNotice(privacyAcceptIn, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling AccountApi->acceptPrivacyNotice: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **privacyAcceptIn** | [**PrivacyAcceptIn**](PrivacyAcceptIn.md)|  | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**MeResponse**](MeResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **deleteMyAccount**
> DeletionResponse deleteMyAccount(acceptLanguage)

Delete My Account

Delete your account and all your data now (hard delete). You are removed from all later training runs; encrypted backups expire by ``backups_purged_by``. If ``firebase_user_deleted`` is false, the app also deletes the Firebase account (``user.delete()``).

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = AccountApi();
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.deleteMyAccount(acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling AccountApi->deleteMyAccount: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**DeletionResponse**](DeletionResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **exportMyData**
> DataExportResponse exportMyData(acceptLanguage)

Export My Data

Everything stored about you as one JSON document: account, profiles (decrypted), events, predictions, check-ins, questions, reactions, devices (no tokens), consent and its history.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = AccountApi();
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.exportMyData(acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling AccountApi->exportMyData: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**DataExportResponse**](DataExportResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getConsent**
> ConsentResponse getConsent(acceptLanguage)

Get Consent

Your training-consent decision (404 until you have made one).

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = AccountApi();
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getConsent(acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling AccountApi->getConsent: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**ConsentResponse**](ConsentResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getMe**
> MeResponse getMe(acceptLanguage)

Get Me

The signed-in account: internal id, role (from the Firebase ``role`` claim), consent and privacy-notice state. Creates the account on the first call.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = AccountApi();
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getMe(acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling AccountApi->getMe: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**MeResponse**](MeResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **getNotices**
> NoticesResponse getNotices(acceptLanguage)

Get Notices

Current privacy notice and training-consent notice (versioned, in the request language), the grievance contact and the deletion period. Public: show it before sign-up.

### Example
```dart
import 'package:kundali_api/api.dart';

final api_instance = AccountApi();
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.getNotices(acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling AccountApi->getNotices: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**NoticesResponse**](NoticesResponse.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **updateConsent**
> ConsentResponse updateConsent(consentIn, acceptLanguage)

Update Consent

Grant or withdraw consent to use your data (without your name, place rounded to the district) to improve predictions. Separate from using the app; audit-logged. Withdrawal excludes you from the next and every later training run.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = AccountApi();
final consentIn = ConsentIn(); // ConsentIn | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.updateConsent(consentIn, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling AccountApi->updateConsent: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **consentIn** | [**ConsentIn**](ConsentIn.md)|  | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**ConsentResponse**](ConsentResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

