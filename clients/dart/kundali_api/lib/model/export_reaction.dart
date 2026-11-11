//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ExportReaction {
  /// Returns a new [ExportReaction] instance.
  ExportReaction({
    required this.scope,
    required this.moonSign,
    required this.profileId,
    required this.period,
    required this.startDate,
    required this.reaction,
    required this.recordedAt,
  });

  ExportReactionScopeEnum scope;

  int? moonSign;

  String? profileId;

  String period;

  DateTime startDate;

  ExportReactionReactionEnum reaction;

  DateTime recordedAt;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ExportReaction &&
    other.scope == scope &&
    other.moonSign == moonSign &&
    other.profileId == profileId &&
    other.period == period &&
    other.startDate == startDate &&
    other.reaction == reaction &&
    other.recordedAt == recordedAt;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (scope.hashCode) +
    (moonSign == null ? 0 : moonSign!.hashCode) +
    (profileId == null ? 0 : profileId!.hashCode) +
    (period.hashCode) +
    (startDate.hashCode) +
    (reaction.hashCode) +
    (recordedAt.hashCode);

  @override
  String toString() => 'ExportReaction[scope=$scope, moonSign=$moonSign, profileId=$profileId, period=$period, startDate=$startDate, reaction=$reaction, recordedAt=$recordedAt]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'scope'] = this.scope;
    if (this.moonSign != null) {
      json[r'moon_sign'] = this.moonSign;
    } else {
      json[r'moon_sign'] = null;
    }
    if (this.profileId != null) {
      json[r'profile_id'] = this.profileId;
    } else {
      json[r'profile_id'] = null;
    }
      json[r'period'] = this.period;
      json[r'start_date'] = _dateFormatter.format(this.startDate.toUtc());
      json[r'reaction'] = this.reaction;
      json[r'recorded_at'] = this.recordedAt.toUtc().toIso8601String();
    return json;
  }

  /// Returns a new [ExportReaction] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ExportReaction? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ExportReaction[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ExportReaction[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ExportReaction(
        scope: ExportReactionScopeEnum.fromJson(json[r'scope'])!,
        moonSign: mapValueOfType<int>(json, r'moon_sign'),
        profileId: mapValueOfType<String>(json, r'profile_id'),
        period: mapValueOfType<String>(json, r'period')!,
        startDate: mapDateTime(json, r'start_date', r'')!,
        reaction: ExportReactionReactionEnum.fromJson(json[r'reaction'])!,
        recordedAt: mapDateTime(json, r'recorded_at', r'')!,
      );
    }
    return null;
  }

  static List<ExportReaction> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ExportReaction>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ExportReaction.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ExportReaction> mapFromJson(dynamic json) {
    final map = <String, ExportReaction>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ExportReaction.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ExportReaction-objects as value to a dart map
  static Map<String, List<ExportReaction>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ExportReaction>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ExportReaction.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'scope',
    'moon_sign',
    'profile_id',
    'period',
    'start_date',
    'reaction',
    'recorded_at',
  };
}


class ExportReactionScopeEnum {
  /// Instantiate a new enum with the provided [value].
  const ExportReactionScopeEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const sign = ExportReactionScopeEnum._(r'sign');
  static const profile = ExportReactionScopeEnum._(r'profile');

  /// List of all possible values in this [enum][ExportReactionScopeEnum].
  static const values = <ExportReactionScopeEnum>[
    sign,
    profile,
  ];

  static ExportReactionScopeEnum? fromJson(dynamic value) => ExportReactionScopeEnumTypeTransformer().decode(value);

  static List<ExportReactionScopeEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ExportReactionScopeEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ExportReactionScopeEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ExportReactionScopeEnum] to String,
/// and [decode] dynamic data back to [ExportReactionScopeEnum].
class ExportReactionScopeEnumTypeTransformer {
  factory ExportReactionScopeEnumTypeTransformer() => _instance ??= const ExportReactionScopeEnumTypeTransformer._();

  const ExportReactionScopeEnumTypeTransformer._();

  String encode(ExportReactionScopeEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ExportReactionScopeEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ExportReactionScopeEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'sign': return ExportReactionScopeEnum.sign;
        case r'profile': return ExportReactionScopeEnum.profile;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ExportReactionScopeEnumTypeTransformer] instance.
  static ExportReactionScopeEnumTypeTransformer? _instance;
}



class ExportReactionReactionEnum {
  /// Instantiate a new enum with the provided [value].
  const ExportReactionReactionEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const up = ExportReactionReactionEnum._(r'up');
  static const down = ExportReactionReactionEnum._(r'down');

  /// List of all possible values in this [enum][ExportReactionReactionEnum].
  static const values = <ExportReactionReactionEnum>[
    up,
    down,
  ];

  static ExportReactionReactionEnum? fromJson(dynamic value) => ExportReactionReactionEnumTypeTransformer().decode(value);

  static List<ExportReactionReactionEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ExportReactionReactionEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ExportReactionReactionEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ExportReactionReactionEnum] to String,
/// and [decode] dynamic data back to [ExportReactionReactionEnum].
class ExportReactionReactionEnumTypeTransformer {
  factory ExportReactionReactionEnumTypeTransformer() => _instance ??= const ExportReactionReactionEnumTypeTransformer._();

  const ExportReactionReactionEnumTypeTransformer._();

  String encode(ExportReactionReactionEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ExportReactionReactionEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ExportReactionReactionEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'up': return ExportReactionReactionEnum.up;
        case r'down': return ExportReactionReactionEnum.down;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ExportReactionReactionEnumTypeTransformer] instance.
  static ExportReactionReactionEnumTypeTransformer? _instance;
}


