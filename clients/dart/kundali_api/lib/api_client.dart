//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ApiClient {
  ApiClient({this.basePath = 'http://127.0.0.1:4010', this.authentication,});

  final String basePath;
  final Authentication? authentication;

  var _client = Client();
  final _defaultHeaderMap = <String, String>{};

  /// Returns the current HTTP [Client] instance to use in this class.
  ///
  /// The return value is guaranteed to never be null.
  Client get client => _client;

  /// Requests to use a new HTTP [Client] in this class.
  set client(Client newClient) {
    _client = newClient;
  }

  Map<String, String> get defaultHeaderMap => _defaultHeaderMap;

  void addDefaultHeader(String key, String value) {
     _defaultHeaderMap[key] = value;
  }

  // We don't use a Map<String, String> for queryParams.
  // If collectionFormat is 'multi', a key might appear multiple times.
  Future<Response> invokeAPI(
    String path,
    String method,
    List<QueryParam> queryParams,
    Object? body,
    Map<String, String> headerParams,
    Map<String, String> formParams,
    String? contentType,
  ) async {
    await authentication?.applyToParams(queryParams, headerParams);

    headerParams.addAll(_defaultHeaderMap);
    if (contentType != null) {
      headerParams['Content-Type'] = contentType;
    }

    final urlEncodedQueryParams = queryParams.map((param) => '$param');
    final queryString = urlEncodedQueryParams.isNotEmpty ? '?${urlEncodedQueryParams.join('&')}' : '';
    final uri = Uri.parse('$basePath$path$queryString');

    try {
      // Special case for uploading a single file which isn't a 'multipart/form-data'.
      if (
        body is MultipartFile && (contentType == null ||
        !contentType.toLowerCase().startsWith('multipart/form-data'))
      ) {
        final request = StreamedRequest(method, uri);
        request.headers.addAll(headerParams);
        request.contentLength = body.length;
        body.finalize().listen(
          request.sink.add,
          onDone: request.sink.close,
          // ignore: avoid_types_on_closure_parameters
          onError: (Object error, StackTrace trace) => request.sink.close(),
          cancelOnError: true,
        );
        final response = await _client.send(request);
        return Response.fromStream(response);
      }

      if (body is MultipartRequest) {
        final request = MultipartRequest(method, uri);
        request.fields.addAll(body.fields);
        request.files.addAll(body.files);
        request.headers.addAll(body.headers);
        request.headers.addAll(headerParams);
        final response = await _client.send(request);
        return Response.fromStream(response);
      }

      final msgBody = contentType == 'application/x-www-form-urlencoded'
        ? formParams
        : await serializeAsync(body);
      final nullableHeaderParams = headerParams.isEmpty ? null : headerParams;

      switch(method) {
        case 'POST': return await _client.post(uri, headers: nullableHeaderParams, body: msgBody,);
        case 'PUT': return await _client.put(uri, headers: nullableHeaderParams, body: msgBody,);
        case 'DELETE': return await _client.delete(uri, headers: nullableHeaderParams, body: msgBody,);
        case 'PATCH': return await _client.patch(uri, headers: nullableHeaderParams, body: msgBody,);
        case 'HEAD': return await _client.head(uri, headers: nullableHeaderParams,);
        case 'GET': return await _client.get(uri, headers: nullableHeaderParams,);
      }
    } on SocketException catch (error, trace) {
      throw ApiException.withInner(
        HttpStatus.badRequest,
        'Socket operation failed: $method $path',
        error,
        trace,
      );
    } on TlsException catch (error, trace) {
      throw ApiException.withInner(
        HttpStatus.badRequest,
        'TLS/SSL communication failed: $method $path',
        error,
        trace,
      );
    } on IOException catch (error, trace) {
      throw ApiException.withInner(
        HttpStatus.badRequest,
        'I/O operation failed: $method $path',
        error,
        trace,
      );
    } on ClientException catch (error, trace) {
      throw ApiException.withInner(
        HttpStatus.badRequest,
        'HTTP connection failed: $method $path',
        error,
        trace,
      );
    } on Exception catch (error, trace) {
      throw ApiException.withInner(
        HttpStatus.badRequest,
        'Exception occurred: $method $path',
        error,
        trace,
      );
    }

    throw ApiException(
      HttpStatus.badRequest,
      'Invalid HTTP operation: $method $path',
    );
  }

  Future<dynamic> deserializeAsync(String value, String targetType, {bool growable = false,}) async =>
    // ignore: deprecated_member_use_from_same_package
    deserialize(value, targetType, growable: growable);

  @Deprecated('Scheduled for removal in OpenAPI Generator 6.x. Use deserializeAsync() instead.')
  dynamic deserialize(String value, String targetType, {bool growable = false,}) {
    // Remove all spaces. Necessary for regular expressions as well.
    targetType = targetType.replaceAll(' ', ''); // ignore: parameter_assignments

    // If the expected target type is String, nothing to do...
    return targetType == 'String'
      ? value
      : fromJson(json.decode(value), targetType, growable: growable);
  }

  // ignore: deprecated_member_use_from_same_package
  Future<String> serializeAsync(Object? value) async => serialize(value);

  @Deprecated('Scheduled for removal in OpenAPI Generator 6.x. Use serializeAsync() instead.')
  String serialize(Object? value) => value == null ? '' : json.encode(value);

  /// Returns a native instance of an OpenAPI class matching the [specified type][targetType].
  static dynamic fromJson(dynamic value, String targetType, {bool growable = false,}) {
    try {
      switch (targetType) {
        case 'String':
          return value is String ? value : value.toString();
        case 'int':
          return value is int ? value : int.parse('$value');
        case 'double':
          return value is double ? value : double.parse('$value');
        case 'bool':
          if (value is bool) {
            return value;
          }
          final valueString = '$value'.toLowerCase();
          return valueString == 'true' || valueString == '1';
        case 'DateTime':
          return value is DateTime ? value : DateTime.tryParse(value);
        case 'AccountDeleted':
          return AccountDeleted.fromJson(value);
        case 'ActivationWindow':
          return ActivationWindow.fromJson(value);
        case 'AfflictionOut':
          return AfflictionOut.fromJson(value);
        case 'Answer':
          return Answer.fromJson(value);
        case 'ApiSchemasResponsesVersions':
          return ApiSchemasResponsesVersions.fromJson(value);
        case 'AreaOut':
          return AreaOut.fromJson(value);
        case 'ArgsValue':
          return ArgsValue.fromJson(value);
        case 'Ashtakavarga':
          return Ashtakavarga.fromJson(value);
        case 'AshtakavargaResponse':
          return AshtakavargaResponse.fromJson(value);
        case 'Ayanamsa':
          return AyanamsaTypeTransformer().decode(value);
        case 'BirthDetails':
          return BirthDetails.fromJson(value);
        case 'BirthInput':
          return BirthInput.fromJson(value);
        case 'BirthMoment':
          return BirthMoment.fromJson(value);
        case 'BirthPlace':
          return BirthPlace.fromJson(value);
        case 'BirthReport':
          return BirthReport.fromJson(value);
        case 'BirthReportResponse':
          return BirthReportResponse.fromJson(value);
        case 'BirthTimeAccuracy':
          return BirthTimeAccuracyTypeTransformer().decode(value);
        case 'Chart':
          return Chart.fromJson(value);
        case 'ChartImagePreviewIn':
          return ChartImagePreviewIn.fromJson(value);
        case 'ChartPreview':
          return ChartPreview.fromJson(value);
        case 'ChartPreviewIn':
          return ChartPreviewIn.fromJson(value);
        case 'ChartResponse':
          return ChartResponse.fromJson(value);
        case 'ChartSettings':
          return ChartSettings.fromJson(value);
        case 'Conjunction':
          return Conjunction.fromJson(value);
        case 'Consent':
          return Consent.fromJson(value);
        case 'ConsentChange':
          return ConsentChange.fromJson(value);
        case 'ConsentIn':
          return ConsentIn.fromJson(value);
        case 'ConsentResponse':
          return ConsentResponse.fromJson(value);
        case 'CurrentDasha':
          return CurrentDasha.fromJson(value);
        case 'CurrentDashaResponse':
          return CurrentDashaResponse.fromJson(value);
        case 'DashaBlock':
          return DashaBlock.fromJson(value);
        case 'DashaNode':
          return DashaNode.fromJson(value);
        case 'DashaOut':
          return DashaOut.fromJson(value);
        case 'DashaPeriod':
          return DashaPeriod.fromJson(value);
        case 'DashaSettings':
          return DashaSettings.fromJson(value);
        case 'DashaSystem':
          return DashaSystemTypeTransformer().decode(value);
        case 'DashaTimeline':
          return DashaTimeline.fromJson(value);
        case 'DashaTimelineResponse':
          return DashaTimelineResponse.fromJson(value);
        case 'DashaUseOut':
          return DashaUseOut.fromJson(value);
        case 'DataExport':
          return DataExport.fromJson(value);
        case 'DataExportResponse':
          return DataExportResponse.fromJson(value);
        case 'DelayOut':
          return DelayOut.fromJson(value);
        case 'DeletionResponse':
          return DeletionResponse.fromJson(value);
        case 'Device':
          return Device.fromJson(value);
        case 'DeviceIn':
          return DeviceIn.fromJson(value);
        case 'DevicePage':
          return DevicePage.fromJson(value);
        case 'DevicePageResponse':
          return DevicePageResponse.fromJson(value);
        case 'DeviceResponse':
          return DeviceResponse.fromJson(value);
        case 'DhaiyaOut':
          return DhaiyaOut.fromJson(value);
        case 'Dignity':
          return DignityTypeTransformer().decode(value);
        case 'DoshaList':
          return DoshaList.fromJson(value);
        case 'DoshaListResponse':
          return DoshaListResponse.fromJson(value);
        case 'DoshaSection':
          return DoshaSection.fromJson(value);
        case 'DoubleTransitOut':
          return DoubleTransitOut.fromJson(value);
        case 'EventOut':
          return EventOut.fromJson(value);
        case 'EventSource':
          return EventSourceTypeTransformer().decode(value);
        case 'EventType':
          return EventTypeTypeTransformer().decode(value);
        case 'ExportPrediction':
          return ExportPrediction.fromJson(value);
        case 'ExportReaction':
          return ExportReaction.fromJson(value);
        case 'Feedback':
          return Feedback.fromJson(value);
        case 'FeedbackIn':
          return FeedbackIn.fromJson(value);
        case 'FeedbackResponse':
          return FeedbackResponse.fromJson(value);
        case 'FieldError':
          return FieldError.fromJson(value);
        case 'FindingsOut':
          return FindingsOut.fromJson(value);
        case 'FindingsResponse':
          return FindingsResponse.fromJson(value);
        case 'Friendship':
          return Friendship.fromJson(value);
        case 'Gender':
          return GenderTypeTransformer().decode(value);
        case 'Health':
          return Health.fromJson(value);
        case 'HealthResponse':
          return HealthResponse.fromJson(value);
        case 'Horoscope':
          return Horoscope.fromJson(value);
        case 'HoroscopeModelsVersions':
          return HoroscopeModelsVersions.fromJson(value);
        case 'HoroscopePeriod':
          return HoroscopePeriodTypeTransformer().decode(value);
        case 'HoroscopeResponse':
          return HoroscopeResponse.fromJson(value);
        case 'House':
          return House.fromJson(value);
        case 'HouseSystem':
          return HouseSystemTypeTransformer().decode(value);
        case 'IntakeOut':
          return IntakeOut.fromJson(value);
        case 'KeyDateOut':
          return KeyDateOut.fromJson(value);
        case 'KeyEventOut':
          return KeyEventOut.fromJson(value);
        case 'KootaResult':
          return KootaResult.fromJson(value);
        case 'LifeAreaSummary':
          return LifeAreaSummary.fromJson(value);
        case 'LifeEvent':
          return LifeEvent.fromJson(value);
        case 'LifeEventBatchIn':
          return LifeEventBatchIn.fromJson(value);
        case 'LifeEventIn':
          return LifeEventIn.fromJson(value);
        case 'LifeEventList':
          return LifeEventList.fromJson(value);
        case 'LifeEventListResponse':
          return LifeEventListResponse.fromJson(value);
        case 'LifeEventPage':
          return LifeEventPage.fromJson(value);
        case 'LifeEventPageResponse':
          return LifeEventPageResponse.fromJson(value);
        case 'LifeEventResponse':
          return LifeEventResponse.fromJson(value);
        case 'LikelihoodOut':
          return LikelihoodOut.fromJson(value);
        case 'LocalizedDosha':
          return LocalizedDosha.fromJson(value);
        case 'LocalizedFindings':
          return LocalizedFindings.fromJson(value);
        case 'LocalizedKoota':
          return LocalizedKoota.fromJson(value);
        case 'LocalizedManglik':
          return LocalizedManglik.fromJson(value);
        case 'LocalizedRemedy':
          return LocalizedRemedy.fromJson(value);
        case 'LocalizedRule':
          return LocalizedRule.fromJson(value);
        case 'LoginIn':
          return LoginIn.fromJson(value);
        case 'LuckyOut':
          return LuckyOut.fromJson(value);
        case 'LunarMonth':
          return LunarMonth.fromJson(value);
        case 'ManglikResult':
          return ManglikResult.fromJson(value);
        case 'MatchingIn':
          return MatchingIn.fromJson(value);
        case 'MatchingOut':
          return MatchingOut.fromJson(value);
        case 'MatchingResponse':
          return MatchingResponse.fromJson(value);
        case 'MatchingSettings':
          return MatchingSettings.fromJson(value);
        case 'MatchingText':
          return MatchingText.fromJson(value);
        case 'Me':
          return Me.fromJson(value);
        case 'MeResponse':
          return MeResponse.fromJson(value);
        case 'Meta':
          return Meta.fromJson(value);
        case 'ModelSource':
          return ModelSource.fromJson(value);
        case 'MonthOut':
          return MonthOut.fromJson(value);
        case 'MonthWorking':
          return MonthWorking.fromJson(value);
        case 'Msg':
          return Msg.fromJson(value);
        case 'NatalTransit':
          return NatalTransit.fromJson(value);
        case 'NodeType':
          return NodeTypeTypeTransformer().decode(value);
        case 'Notice':
          return Notice.fromJson(value);
        case 'Notices':
          return Notices.fromJson(value);
        case 'NoticesResponse':
          return NoticesResponse.fromJson(value);
        case 'Panchang':
          return Panchang.fromJson(value);
        case 'PanchangResponse':
          return PanchangResponse.fromJson(value);
        case 'PanchangSettings':
          return PanchangSettings.fromJson(value);
        case 'PanchangSpan':
          return PanchangSpan.fromJson(value);
        case 'PasswordChangeIn':
          return PasswordChangeIn.fromJson(value);
        case 'PendingFeedback':
          return PendingFeedback.fromJson(value);
        case 'PendingFeedbackPage':
          return PendingFeedbackPage.fromJson(value);
        case 'PendingFeedbackPageResponse':
          return PendingFeedbackPageResponse.fromJson(value);
        case 'PlaceList':
          return PlaceList.fromJson(value);
        case 'PlaceListResponse':
          return PlaceListResponse.fromJson(value);
        case 'PlaceResult':
          return PlaceResult.fromJson(value);
        case 'Placement':
          return Placement.fromJson(value);
        case 'Planet':
          return PlanetTypeTransformer().decode(value);
        case 'PlanetPlacement':
          return PlanetPlacement.fromJson(value);
        case 'PlanetaryWar':
          return PlanetaryWar.fromJson(value);
        case 'PredictionOut':
          return PredictionOut.fromJson(value);
        case 'PrivacyAcceptIn':
          return PrivacyAcceptIn.fromJson(value);
        case 'Problem':
          return Problem.fromJson(value);
        case 'Profile':
          return Profile.fromJson(value);
        case 'ProfileIn':
          return ProfileIn.fromJson(value);
        case 'ProfilePage':
          return ProfilePage.fromJson(value);
        case 'ProfilePageResponse':
          return ProfilePageResponse.fromJson(value);
        case 'ProfileResponse':
          return ProfileResponse.fromJson(value);
        case 'QuestionAnswerResponse':
          return QuestionAnswerResponse.fromJson(value);
        case 'QuestionIn':
          return QuestionIn.fromJson(value);
        case 'QuestionPage':
          return QuestionPage.fromJson(value);
        case 'QuestionPageResponse':
          return QuestionPageResponse.fromJson(value);
        case 'QuestionVersions':
          return QuestionVersions.fromJson(value);
        case 'Reaction':
          return Reaction.fromJson(value);
        case 'ReactionIn':
          return ReactionIn.fromJson(value);
        case 'ReactionResponse':
          return ReactionResponse.fromJson(value);
        case 'ReasonOut':
          return ReasonOut.fromJson(value);
        case 'RefreshIn':
          return RefreshIn.fromJson(value);
        case 'RegisterIn':
          return RegisterIn.fromJson(value);
        case 'Relation':
          return RelationTypeTransformer().decode(value);
        case 'Relationship':
          return RelationshipTypeTransformer().decode(value);
        case 'RemedyOut':
          return RemedyOut.fromJson(value);
        case 'ReportRule':
          return ReportRule.fromJson(value);
        case 'ReportSummary':
          return ReportSummary.fromJson(value);
        case 'RoleOut':
          return RoleOut.fromJson(value);
        case 'RuleSettings':
          return RuleSettings.fromJson(value);
        case 'SadeSatiOut':
          return SadeSatiOut.fromJson(value);
        case 'SadeSatiPhaseOut':
          return SadeSatiPhaseOut.fromJson(value);
        case 'SaturnPhase':
          return SaturnPhase.fromJson(value);
        case 'SaturnSegment':
          return SaturnSegment.fromJson(value);
        case 'SaturnStatus':
          return SaturnStatus.fromJson(value);
        case 'Session':
          return Session.fromJson(value);
        case 'SessionResponse':
          return SessionResponse.fromJson(value);
        case 'SignKey':
          return SignKeyTypeTransformer().decode(value);
        case 'SignificatorOut':
          return SignificatorOut.fromJson(value);
        case 'StoredQuestion':
          return StoredQuestion.fromJson(value);
        case 'TenantKundli':
          return TenantKundli.fromJson(value);
        case 'TenantKundliResponse':
          return TenantKundliResponse.fromJson(value);
        case 'TenantMe':
          return TenantMe.fromJson(value);
        case 'TenantMeResponse':
          return TenantMeResponse.fromJson(value);
        case 'TimeWindow':
          return TimeWindow.fromJson(value);
        case 'TimeWindowOut':
          return TimeWindowOut.fromJson(value);
        case 'TopicChoice':
          return TopicChoice.fromJson(value);
        case 'TransitReport':
          return TransitReport.fromJson(value);
        case 'TransitsResponse':
          return TransitsResponse.fromJson(value);
        case 'VargaChart':
          return VargaChart.fromJson(value);
        case 'VargaChartResponse':
          return VargaChartResponse.fromJson(value);
        case 'VargaMethods':
          return VargaMethods.fromJson(value);
        case 'VargaPlacement':
          return VargaPlacement.fromJson(value);
        case 'VargaPlanet':
          return VargaPlanet.fromJson(value);
        case 'VarshphalOut':
          return VarshphalOut.fromJson(value);
        case 'VersionResponse':
          return VersionResponse.fromJson(value);
        case 'WindowOut':
          return WindowOut.fromJson(value);
        case 'WindowWorking':
          return WindowWorking.fromJson(value);
        case 'Working':
          return Working.fromJson(value);
        case 'YogaList':
          return YogaList.fromJson(value);
        case 'YogaListResponse':
          return YogaListResponse.fromJson(value);
        case 'YogaSection':
          return YogaSection.fromJson(value);
        default:
          dynamic match;
          if (value is List && (match = _regList.firstMatch(targetType)?.group(1)) != null) {
            return value
              .map<dynamic>((dynamic v) => fromJson(v, match, growable: growable,))
              .toList(growable: growable);
          }
          if (value is Set && (match = _regSet.firstMatch(targetType)?.group(1)) != null) {
            return value
              .map<dynamic>((dynamic v) => fromJson(v, match, growable: growable,))
              .toSet();
          }
          if (value is Map && (match = _regMap.firstMatch(targetType)?.group(1)) != null) {
            return Map<String, dynamic>.fromIterables(
              value.keys.cast<String>(),
              value.values.map<dynamic>((dynamic v) => fromJson(v, match, growable: growable,)),
            );
          }
      }
    } on Exception catch (error, trace) {
      throw ApiException.withInner(HttpStatus.internalServerError, 'Exception during deserialization.', error, trace,);
    }
    throw ApiException(HttpStatus.internalServerError, 'Could not find a suitable class for deserialization',);
  }
}

/// Primarily intended for use in an isolate.
class DeserializationMessage {
  const DeserializationMessage({
    required this.json,
    required this.targetType,
    this.growable = false,
  });

  /// The JSON value to deserialize.
  final String json;

  /// Target type to deserialize to.
  final String targetType;

  /// Whether to make deserialized lists or maps growable.
  final bool growable;
}

/// Primarily intended for use in an isolate.
Future<dynamic> decodeAsync(DeserializationMessage message) async {
  // Remove all spaces. Necessary for regular expressions as well.
  final targetType = message.targetType.replaceAll(' ', '');

  // If the expected target type is String, nothing to do...
  return targetType == 'String'
    ? message.json
    : json.decode(message.json);
}

/// Primarily intended for use in an isolate.
Future<dynamic> deserializeAsync(DeserializationMessage message) async {
  // Remove all spaces. Necessary for regular expressions as well.
  final targetType = message.targetType.replaceAll(' ', '');

  // If the expected target type is String, nothing to do...
  return targetType == 'String'
    ? message.json
    : ApiClient.fromJson(
        json.decode(message.json),
        targetType,
        growable: message.growable,
      );
}

/// Primarily intended for use in an isolate.
Future<String> serializeAsync(Object? value) async => value == null ? '' : json.encode(value);
