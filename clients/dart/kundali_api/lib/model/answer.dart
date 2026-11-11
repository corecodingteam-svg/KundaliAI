//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class Answer {
  /// Returns a new [Answer] instance.
  Answer({
    required this.questionId,
    required this.text,
    required this.language,
    required this.asOf,
    required this.intake,
    this.topicChoices = const [],
    required this.refused,
    required this.refusalKey,
    required this.refusal,
    required this.rangeStart,
    required this.rangeEnd,
    required this.summary,
    required this.likelihood,
    this.windows = const [],
    this.delayingFactors = const [],
    this.monthlyScores = const [],
    this.predictionIds = const [],
    this.working,
    required this.versions,
    required this.disclaimer,
    this.about,
  });

  String questionId;

  /// The question as asked (absent when only a topic was chosen)
  String? text;

  String language;

  /// The search starts with the following month
  DateTime asOf;

  IntakeOut intake;

  /// Topics to choose from when intake.needs_topic is true
  List<TopicChoice> topicChoices;

  /// True for sensitive or out-of-scope questions
  bool refused;

  String? refusalKey;

  String? refusal;

  DateTime? rangeStart;

  DateTime? rangeEnd;

  String summary;

  LikelihoodOut? likelihood;

  List<WindowOut> windows;

  List<DelayOut> delayingFactors;

  List<MonthOut> monthlyScores;

  List<String> predictionIds;

  Working? working;

  QuestionVersions versions;

  String disclaimer;

  /// family = asked on one of the user's saved family profiles; same rules and disclaimer
  AnswerAboutEnum? about;

  @override
  bool operator ==(Object other) => identical(this, other) || other is Answer &&
    other.questionId == questionId &&
    other.text == text &&
    other.language == language &&
    other.asOf == asOf &&
    other.intake == intake &&
    _deepEquality.equals(other.topicChoices, topicChoices) &&
    other.refused == refused &&
    other.refusalKey == refusalKey &&
    other.refusal == refusal &&
    other.rangeStart == rangeStart &&
    other.rangeEnd == rangeEnd &&
    other.summary == summary &&
    other.likelihood == likelihood &&
    _deepEquality.equals(other.windows, windows) &&
    _deepEquality.equals(other.delayingFactors, delayingFactors) &&
    _deepEquality.equals(other.monthlyScores, monthlyScores) &&
    _deepEquality.equals(other.predictionIds, predictionIds) &&
    other.working == working &&
    other.versions == versions &&
    other.disclaimer == disclaimer &&
    other.about == about;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (questionId.hashCode) +
    (text == null ? 0 : text!.hashCode) +
    (language.hashCode) +
    (asOf.hashCode) +
    (intake.hashCode) +
    (topicChoices.hashCode) +
    (refused.hashCode) +
    (refusalKey == null ? 0 : refusalKey!.hashCode) +
    (refusal == null ? 0 : refusal!.hashCode) +
    (rangeStart == null ? 0 : rangeStart!.hashCode) +
    (rangeEnd == null ? 0 : rangeEnd!.hashCode) +
    (summary.hashCode) +
    (likelihood == null ? 0 : likelihood!.hashCode) +
    (windows.hashCode) +
    (delayingFactors.hashCode) +
    (monthlyScores.hashCode) +
    (predictionIds.hashCode) +
    (working == null ? 0 : working!.hashCode) +
    (versions.hashCode) +
    (disclaimer.hashCode) +
    (about == null ? 0 : about!.hashCode);

  @override
  String toString() => 'Answer[questionId=$questionId, text=$text, language=$language, asOf=$asOf, intake=$intake, topicChoices=$topicChoices, refused=$refused, refusalKey=$refusalKey, refusal=$refusal, rangeStart=$rangeStart, rangeEnd=$rangeEnd, summary=$summary, likelihood=$likelihood, windows=$windows, delayingFactors=$delayingFactors, monthlyScores=$monthlyScores, predictionIds=$predictionIds, working=$working, versions=$versions, disclaimer=$disclaimer, about=$about]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'question_id'] = this.questionId;
    if (this.text != null) {
      json[r'text'] = this.text;
    } else {
      json[r'text'] = null;
    }
      json[r'language'] = this.language;
      json[r'as_of'] = _dateFormatter.format(this.asOf.toUtc());
      json[r'intake'] = this.intake;
      json[r'topic_choices'] = this.topicChoices;
      json[r'refused'] = this.refused;
    if (this.refusalKey != null) {
      json[r'refusal_key'] = this.refusalKey;
    } else {
      json[r'refusal_key'] = null;
    }
    if (this.refusal != null) {
      json[r'refusal'] = this.refusal;
    } else {
      json[r'refusal'] = null;
    }
    if (this.rangeStart != null) {
      json[r'range_start'] = _dateFormatter.format(this.rangeStart!.toUtc());
    } else {
      json[r'range_start'] = null;
    }
    if (this.rangeEnd != null) {
      json[r'range_end'] = _dateFormatter.format(this.rangeEnd!.toUtc());
    } else {
      json[r'range_end'] = null;
    }
      json[r'summary'] = this.summary;
    if (this.likelihood != null) {
      json[r'likelihood'] = this.likelihood;
    } else {
      json[r'likelihood'] = null;
    }
      json[r'windows'] = this.windows;
      json[r'delaying_factors'] = this.delayingFactors;
      json[r'monthly_scores'] = this.monthlyScores;
      json[r'prediction_ids'] = this.predictionIds;
    if (this.working != null) {
      json[r'working'] = this.working;
    } else {
      json[r'working'] = null;
    }
      json[r'versions'] = this.versions;
      json[r'disclaimer'] = this.disclaimer;
    if (this.about != null) {
      json[r'about'] = this.about;
    } else {
      json[r'about'] = null;
    }
    return json;
  }

  /// Returns a new [Answer] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static Answer? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "Answer[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "Answer[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return Answer(
        questionId: mapValueOfType<String>(json, r'question_id')!,
        text: mapValueOfType<String>(json, r'text'),
        language: mapValueOfType<String>(json, r'language')!,
        asOf: mapDateTime(json, r'as_of', r'')!,
        intake: IntakeOut.fromJson(json[r'intake'])!,
        topicChoices: TopicChoice.listFromJson(json[r'topic_choices']),
        refused: mapValueOfType<bool>(json, r'refused')!,
        refusalKey: mapValueOfType<String>(json, r'refusal_key'),
        refusal: mapValueOfType<String>(json, r'refusal'),
        rangeStart: mapDateTime(json, r'range_start', r''),
        rangeEnd: mapDateTime(json, r'range_end', r''),
        summary: mapValueOfType<String>(json, r'summary')!,
        likelihood: LikelihoodOut.fromJson(json[r'likelihood']),
        windows: WindowOut.listFromJson(json[r'windows']),
        delayingFactors: DelayOut.listFromJson(json[r'delaying_factors']),
        monthlyScores: MonthOut.listFromJson(json[r'monthly_scores']),
        predictionIds: json[r'prediction_ids'] is Iterable
            ? (json[r'prediction_ids'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        working: Working.fromJson(json[r'working']),
        versions: QuestionVersions.fromJson(json[r'versions'])!,
        disclaimer: mapValueOfType<String>(json, r'disclaimer')!,
        about: AnswerAboutEnum.fromJson(json[r'about']),
      );
    }
    return null;
  }

  static List<Answer> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Answer>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Answer.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, Answer> mapFromJson(dynamic json) {
    final map = <String, Answer>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = Answer.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of Answer-objects as value to a dart map
  static Map<String, List<Answer>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<Answer>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = Answer.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'question_id',
    'text',
    'language',
    'as_of',
    'intake',
    'topic_choices',
    'refused',
    'refusal_key',
    'refusal',
    'range_start',
    'range_end',
    'summary',
    'likelihood',
    'windows',
    'delaying_factors',
    'monthly_scores',
    'prediction_ids',
    'versions',
    'disclaimer',
  };
}

/// family = asked on one of the user's saved family profiles; same rules and disclaimer
class AnswerAboutEnum {
  /// Instantiate a new enum with the provided [value].
  const AnswerAboutEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const self = AnswerAboutEnum._(r'self');
  static const family = AnswerAboutEnum._(r'family');

  /// List of all possible values in this [enum][AnswerAboutEnum].
  static const values = <AnswerAboutEnum>[
    self,
    family,
  ];

  static AnswerAboutEnum? fromJson(dynamic value) => AnswerAboutEnumTypeTransformer().decode(value);

  static List<AnswerAboutEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <AnswerAboutEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = AnswerAboutEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [AnswerAboutEnum] to String,
/// and [decode] dynamic data back to [AnswerAboutEnum].
class AnswerAboutEnumTypeTransformer {
  factory AnswerAboutEnumTypeTransformer() => _instance ??= const AnswerAboutEnumTypeTransformer._();

  const AnswerAboutEnumTypeTransformer._();

  String encode(AnswerAboutEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a AnswerAboutEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  AnswerAboutEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'self': return AnswerAboutEnum.self;
        case r'family': return AnswerAboutEnum.family;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [AnswerAboutEnumTypeTransformer] instance.
  static AnswerAboutEnumTypeTransformer? _instance;
}


