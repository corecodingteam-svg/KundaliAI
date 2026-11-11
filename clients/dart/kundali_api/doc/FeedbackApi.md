# kundali_api.api.FeedbackApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**listPendingFeedback**](FeedbackApi.md#listpendingfeedback) | **GET** /v1/feedback/pending | List Pending Feedback
[**submitHoroscopeReaction**](FeedbackApi.md#submithoroscopereaction) | **POST** /v1/horoscope/reactions | Submit Horoscope Reaction
[**submitPredictionFeedback**](FeedbackApi.md#submitpredictionfeedback) | **POST** /v1/predictions/{prediction_id}/feedback | Submit Prediction Feedback


# **listPendingFeedback**
> PendingFeedbackPageResponse listPendingFeedback(cursor, limit, acceptLanguage)

List Pending Feedback

Predictions across your profiles whose window has ended and that await a check-in, oldest first, with the question in your language.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = FeedbackApi();
final cursor = cursor_example; // String | next_cursor from the previous page
final limit = 56; // int | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.listPendingFeedback(cursor, limit, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling FeedbackApi->listPendingFeedback: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **cursor** | **String**| next_cursor from the previous page | [optional] 
 **limit** | **int**|  | [optional] [default to 20]
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**PendingFeedbackPageResponse**](PendingFeedbackPageResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **submitHoroscopeReaction**
> ReactionResponse submitHoroscopeReaction(reactionIn, acceptLanguage)

Submit Horoscope Reaction

Thumbs up/down on a horoscope (one per horoscope; the last one counts). Engagement only: never used as an accuracy label.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = FeedbackApi();
final reactionIn = ReactionIn(); // ReactionIn | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.submitHoroscopeReaction(reactionIn, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling FeedbackApi->submitHoroscopeReaction: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **reactionIn** | [**ReactionIn**](ReactionIn.md)|  | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**ReactionResponse**](ReactionResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **submitPredictionFeedback**
> FeedbackResponse submitPredictionFeedback(predictionId, feedbackIn, acceptLanguage)

Submit Prediction Feedback

Did it happen? Allowed once the prediction window has ended (409 ``feedback_not_due`` before); answering again revises it.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = FeedbackApi();
final predictionId = c1d2e3f4-a5b6-4c7d-8e9f-0a1b2c3d4e5f; // String | From a horoscope or question answer
final feedbackIn = FeedbackIn(); // FeedbackIn | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.submitPredictionFeedback(predictionId, feedbackIn, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling FeedbackApi->submitPredictionFeedback: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **predictionId** | **String**| From a horoscope or question answer | 
 **feedbackIn** | [**FeedbackIn**](FeedbackIn.md)|  | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**FeedbackResponse**](FeedbackResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

