# kundali_api.api.QuestionsApi

## Load the API package
```dart
import 'package:kundali_api/api.dart';
```

All URIs are relative to *http://127.0.0.1:4010*

Method | HTTP request | Description
------------- | ------------- | -------------
[**askQuestion**](QuestionsApi.md#askquestion) | **POST** /v1/profiles/{profile_id}/questions | Ask Question
[**listQuestions**](QuestionsApi.md#listquestions) | **GET** /v1/profiles/{profile_id}/questions | List Questions


# **askQuestion**
> QuestionAnswerResponse askQuestion(profileId, questionIn, acceptLanguage)

Ask Question

Ask a question (\"When will I get married?\") in English or Hindi, or pick a topic from the list when ``intake.needs_topic`` was true. Returns the top 3 windows (relative score, strong / moderate / weak indicators, reasons), delaying factors, the monthly score series and a likelihood label; never a certainty or a percentage. Timings come only from engine calculations.  * A general **health and wellbeing** outlook is answered gently from   the 1st and 6th houses, always suggesting a doctor; specific diseases,   diagnosis, surgery outcomes, death and lifespan are refused. * A question about **another person** (\"When will my son marry?\") is   answered only when asked on that person's saved family profile; on   your own profile it is refused, asking you to select theirs. * Other sensitive questions (gambling, harming others) are refused.  Every answer is stored with one prediction per window for later check-ins (idempotent for the same question on the same day).

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = QuestionsApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final questionIn = QuestionIn(); // QuestionIn | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.askQuestion(profileId, questionIn, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling QuestionsApi->askQuestion: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **questionIn** | [**QuestionIn**](QuestionIn.md)|  | 
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**QuestionAnswerResponse**](QuestionAnswerResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **listQuestions**
> QuestionPageResponse listQuestions(profileId, cursor, limit, acceptLanguage)

List Questions

Question history, newest first.

### Example
```dart
import 'package:kundali_api/api.dart';
// TODO Configure HTTP Bearer authorization: firebase
// Case 1. Use String Token
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken('YOUR_ACCESS_TOKEN');
// Case 2. Use Function which generate token.
// String yourTokenGeneratorFunction() { ... }
//defaultApiClient.getAuthentication<HttpBearerAuth>('firebase').setAccessToken(yourTokenGeneratorFunction);

final api_instance = QuestionsApi();
final profileId = 3f1c2a9e-8b7d-4c21-9a1e-5d6f7a8b9c01; // String | Profile id (yours; others answer 404)
final cursor = cursor_example; // String | next_cursor from the previous page
final limit = 56; // int | 
final acceptLanguage = hi; // String | Response language: en or hi (fallback en)

try {
    final result = api_instance.listQuestions(profileId, cursor, limit, acceptLanguage);
    print(result);
} catch (e) {
    print('Exception when calling QuestionsApi->listQuestions: $e\n');
}
```

### Parameters

Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **profileId** | **String**| Profile id (yours; others answer 404) | 
 **cursor** | **String**| next_cursor from the previous page | [optional] 
 **limit** | **int**|  | [optional] [default to 20]
 **acceptLanguage** | **String**| Response language: en or hi (fallback en) | [optional] [default to 'en']

### Return type

[**QuestionPageResponse**](QuestionPageResponse.md)

### Authorization

[firebase](../README.md#firebase)

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json, application/problem+json

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

