//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class TopicChoice {
  /// Returns a new [TopicChoice] instance.
  TopicChoice({
    required this.topic,
    required this.name,
  });

  TopicChoiceTopicEnum topic;

  String name;

  @override
  bool operator ==(Object other) => identical(this, other) || other is TopicChoice &&
    other.topic == topic &&
    other.name == name;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (topic.hashCode) +
    (name.hashCode);

  @override
  String toString() => 'TopicChoice[topic=$topic, name=$name]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'topic'] = this.topic;
      json[r'name'] = this.name;
    return json;
  }

  /// Returns a new [TopicChoice] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static TopicChoice? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "TopicChoice[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "TopicChoice[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return TopicChoice(
        topic: TopicChoiceTopicEnum.fromJson(json[r'topic'])!,
        name: mapValueOfType<String>(json, r'name')!,
      );
    }
    return null;
  }

  static List<TopicChoice> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <TopicChoice>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = TopicChoice.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, TopicChoice> mapFromJson(dynamic json) {
    final map = <String, TopicChoice>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = TopicChoice.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of TopicChoice-objects as value to a dart map
  static Map<String, List<TopicChoice>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<TopicChoice>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = TopicChoice.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'topic',
    'name',
  };
}


class TopicChoiceTopicEnum {
  /// Instantiate a new enum with the provided [value].
  const TopicChoiceTopicEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const marriage = TopicChoiceTopicEnum._(r'marriage');
  static const careerJob = TopicChoiceTopicEnum._(r'career_job');
  static const business = TopicChoiceTopicEnum._(r'business');
  static const financeWealth = TopicChoiceTopicEnum._(r'finance_wealth');
  static const propertyVehicle = TopicChoiceTopicEnum._(r'property_vehicle');
  static const foreignTravelSettlement = TopicChoiceTopicEnum._(r'foreign_travel_settlement');
  static const education = TopicChoiceTopicEnum._(r'education');
  static const childbirth = TopicChoiceTopicEnum._(r'childbirth');
  static const relationship = TopicChoiceTopicEnum._(r'relationship');
  static const legalMatters = TopicChoiceTopicEnum._(r'legal_matters');
  static const healthWellbeing = TopicChoiceTopicEnum._(r'health_wellbeing');
  static const generalPeriodOutlook = TopicChoiceTopicEnum._(r'general_period_outlook');

  /// List of all possible values in this [enum][TopicChoiceTopicEnum].
  static const values = <TopicChoiceTopicEnum>[
    marriage,
    careerJob,
    business,
    financeWealth,
    propertyVehicle,
    foreignTravelSettlement,
    education,
    childbirth,
    relationship,
    legalMatters,
    healthWellbeing,
    generalPeriodOutlook,
  ];

  static TopicChoiceTopicEnum? fromJson(dynamic value) => TopicChoiceTopicEnumTypeTransformer().decode(value);

  static List<TopicChoiceTopicEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <TopicChoiceTopicEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = TopicChoiceTopicEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [TopicChoiceTopicEnum] to String,
/// and [decode] dynamic data back to [TopicChoiceTopicEnum].
class TopicChoiceTopicEnumTypeTransformer {
  factory TopicChoiceTopicEnumTypeTransformer() => _instance ??= const TopicChoiceTopicEnumTypeTransformer._();

  const TopicChoiceTopicEnumTypeTransformer._();

  String encode(TopicChoiceTopicEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a TopicChoiceTopicEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  TopicChoiceTopicEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'marriage': return TopicChoiceTopicEnum.marriage;
        case r'career_job': return TopicChoiceTopicEnum.careerJob;
        case r'business': return TopicChoiceTopicEnum.business;
        case r'finance_wealth': return TopicChoiceTopicEnum.financeWealth;
        case r'property_vehicle': return TopicChoiceTopicEnum.propertyVehicle;
        case r'foreign_travel_settlement': return TopicChoiceTopicEnum.foreignTravelSettlement;
        case r'education': return TopicChoiceTopicEnum.education;
        case r'childbirth': return TopicChoiceTopicEnum.childbirth;
        case r'relationship': return TopicChoiceTopicEnum.relationship;
        case r'legal_matters': return TopicChoiceTopicEnum.legalMatters;
        case r'health_wellbeing': return TopicChoiceTopicEnum.healthWellbeing;
        case r'general_period_outlook': return TopicChoiceTopicEnum.generalPeriodOutlook;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [TopicChoiceTopicEnumTypeTransformer] instance.
  static TopicChoiceTopicEnumTypeTransformer? _instance;
}


