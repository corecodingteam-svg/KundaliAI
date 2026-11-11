//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class Reaction {
  /// Returns a new [Reaction] instance.
  Reaction({
    required this.scope,
    this.moonSign,
    this.profileId,
    required this.period,
    required this.startDate,
    required this.reaction,
    required this.recordedAt,
  });

  ReactionScopeEnum scope;

  /// For scope=sign
  ///
  /// Minimum value: 1
  /// Maximum value: 12
  int? moonSign;

  /// For scope=profile
  String? profileId;

  ReactionPeriodEnum period;

  /// First day of the horoscope period
  DateTime startDate;

  ReactionReactionEnum reaction;

  DateTime recordedAt;

  @override
  bool operator ==(Object other) => identical(this, other) || other is Reaction &&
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
  String toString() => 'Reaction[scope=$scope, moonSign=$moonSign, profileId=$profileId, period=$period, startDate=$startDate, reaction=$reaction, recordedAt=$recordedAt]';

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

  /// Returns a new [Reaction] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static Reaction? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "Reaction[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "Reaction[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return Reaction(
        scope: ReactionScopeEnum.fromJson(json[r'scope'])!,
        moonSign: mapValueOfType<int>(json, r'moon_sign'),
        profileId: mapValueOfType<String>(json, r'profile_id'),
        period: ReactionPeriodEnum.fromJson(json[r'period'])!,
        startDate: mapDateTime(json, r'start_date', r'')!,
        reaction: ReactionReactionEnum.fromJson(json[r'reaction'])!,
        recordedAt: mapDateTime(json, r'recorded_at', r'')!,
      );
    }
    return null;
  }

  static List<Reaction> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <Reaction>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = Reaction.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, Reaction> mapFromJson(dynamic json) {
    final map = <String, Reaction>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = Reaction.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of Reaction-objects as value to a dart map
  static Map<String, List<Reaction>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<Reaction>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = Reaction.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'scope',
    'period',
    'start_date',
    'reaction',
    'recorded_at',
  };
}


class ReactionScopeEnum {
  /// Instantiate a new enum with the provided [value].
  const ReactionScopeEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const sign = ReactionScopeEnum._(r'sign');
  static const profile = ReactionScopeEnum._(r'profile');

  /// List of all possible values in this [enum][ReactionScopeEnum].
  static const values = <ReactionScopeEnum>[
    sign,
    profile,
  ];

  static ReactionScopeEnum? fromJson(dynamic value) => ReactionScopeEnumTypeTransformer().decode(value);

  static List<ReactionScopeEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ReactionScopeEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ReactionScopeEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ReactionScopeEnum] to String,
/// and [decode] dynamic data back to [ReactionScopeEnum].
class ReactionScopeEnumTypeTransformer {
  factory ReactionScopeEnumTypeTransformer() => _instance ??= const ReactionScopeEnumTypeTransformer._();

  const ReactionScopeEnumTypeTransformer._();

  String encode(ReactionScopeEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ReactionScopeEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ReactionScopeEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'sign': return ReactionScopeEnum.sign;
        case r'profile': return ReactionScopeEnum.profile;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ReactionScopeEnumTypeTransformer] instance.
  static ReactionScopeEnumTypeTransformer? _instance;
}



class ReactionPeriodEnum {
  /// Instantiate a new enum with the provided [value].
  const ReactionPeriodEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const daily = ReactionPeriodEnum._(r'daily');
  static const weekly = ReactionPeriodEnum._(r'weekly');
  static const monthly = ReactionPeriodEnum._(r'monthly');
  static const quarterly = ReactionPeriodEnum._(r'quarterly');
  static const yearly = ReactionPeriodEnum._(r'yearly');

  /// List of all possible values in this [enum][ReactionPeriodEnum].
  static const values = <ReactionPeriodEnum>[
    daily,
    weekly,
    monthly,
    quarterly,
    yearly,
  ];

  static ReactionPeriodEnum? fromJson(dynamic value) => ReactionPeriodEnumTypeTransformer().decode(value);

  static List<ReactionPeriodEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ReactionPeriodEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ReactionPeriodEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ReactionPeriodEnum] to String,
/// and [decode] dynamic data back to [ReactionPeriodEnum].
class ReactionPeriodEnumTypeTransformer {
  factory ReactionPeriodEnumTypeTransformer() => _instance ??= const ReactionPeriodEnumTypeTransformer._();

  const ReactionPeriodEnumTypeTransformer._();

  String encode(ReactionPeriodEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ReactionPeriodEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ReactionPeriodEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'daily': return ReactionPeriodEnum.daily;
        case r'weekly': return ReactionPeriodEnum.weekly;
        case r'monthly': return ReactionPeriodEnum.monthly;
        case r'quarterly': return ReactionPeriodEnum.quarterly;
        case r'yearly': return ReactionPeriodEnum.yearly;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ReactionPeriodEnumTypeTransformer] instance.
  static ReactionPeriodEnumTypeTransformer? _instance;
}



class ReactionReactionEnum {
  /// Instantiate a new enum with the provided [value].
  const ReactionReactionEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const up = ReactionReactionEnum._(r'up');
  static const down = ReactionReactionEnum._(r'down');

  /// List of all possible values in this [enum][ReactionReactionEnum].
  static const values = <ReactionReactionEnum>[
    up,
    down,
  ];

  static ReactionReactionEnum? fromJson(dynamic value) => ReactionReactionEnumTypeTransformer().decode(value);

  static List<ReactionReactionEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ReactionReactionEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ReactionReactionEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ReactionReactionEnum] to String,
/// and [decode] dynamic data back to [ReactionReactionEnum].
class ReactionReactionEnumTypeTransformer {
  factory ReactionReactionEnumTypeTransformer() => _instance ??= const ReactionReactionEnumTypeTransformer._();

  const ReactionReactionEnumTypeTransformer._();

  String encode(ReactionReactionEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ReactionReactionEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ReactionReactionEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'up': return ReactionReactionEnum.up;
        case r'down': return ReactionReactionEnum.down;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ReactionReactionEnumTypeTransformer] instance.
  static ReactionReactionEnumTypeTransformer? _instance;
}


