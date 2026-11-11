# kundali_api.api.EventsApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**createLifeEvent**](EventsApi.md#createlifeevent) | **POST** /v1/profiles/{profile_id}/events | Create Life Event
[**createLifeEventBatch**](EventsApi.md#createlifeeventbatch) | **POST** /v1/profiles/{profile_id}/events/batch | Create Life Event Batch
[**deleteLifeEvent**](EventsApi.md#deletelifeevent) | **DELETE** /v1/profiles/{profile_id}/events/{event_id} | Delete Life Event
[**listLifeEvents**](EventsApi.md#listlifeevents) | **GET** /v1/profiles/{profile_id}/events | List Life Events


# **createLifeEvent**
> LifeEventResponse createLifeEvent(profileId, lifeEventIn, acceptLanguage)

Create Life Event

Record a life event. Month/year precision: send the first day of the month/year. Rejects future dates, dates before birth and duplicates (409 ``duplicate_event``). Notes are encrypted at rest.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = EventsApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final lifeEventIn = LifeEventIn(); // LifeEventIn | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.createLifeEvent(profileId, lifeEventIn, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling EventsApi->createLifeEvent: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **lifeEventIn** | [**LifeEventIn**](LifeEventIn.md)|  | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**LifeEventResponse**](LifeEventResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **createLifeEventBatch**
> LifeEventListResponse createLifeEventBatch(profileId, lifeEventBatchIn, acceptLanguage)

Create Life Event Batch

Onboarding: 3-5 past events in one request, stored all or nothing.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = EventsApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final lifeEventBatchIn = LifeEventBatchIn(); // LifeEventBatchIn | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.createLifeEventBatch(profileId, lifeEventBatchIn, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling EventsApi->createLifeEventBatch: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **lifeEventBatchIn** | [**LifeEventBatchIn**](LifeEventBatchIn.md)|  | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**LifeEventListResponse**](LifeEventListResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **deleteLifeEvent**
> deleteLifeEvent(profileId, eventId, acceptLanguage)

Delete Life Event

Delete a life event.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = EventsApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final eventId = b4c5d6e7-f809-4a1b-9c2d-3e4f5a6b7c8d; // String | Event id
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    api_instance.deleteLifeEvent(profileId, eventId, acceptLanguage);
} catch (e) {
    print('Exception when calling EventsApi->deleteLifeEvent: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **eventId** | **String**| Event id | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

void (empty response body)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **listLifeEvents**
> LifeEventPageResponse listLifeEvents(profileId, cursor, limit, acceptLanguage)

List Life Events

Life events of a profile, by date.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = EventsApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final cursor = cursor_example; // String | next_cursor from the previous page
final limit = 56; // int | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.listLifeEvents(profileId, cursor, limit, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling EventsApi->listLifeEvents: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **cursor** | **String**| next_cursor from the previous page | [optional] 
 **limit** | **int**|  | [optional] [default to 50]
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**LifeEventPageResponse**](LifeEventPageResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

