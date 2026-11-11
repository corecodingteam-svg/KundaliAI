//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class MatchingSettings {
  /// Returns a new [MatchingSettings] instance.
  MatchingSettings({
    this.nadiCancellations = const [],
    this.bhakootCancellations = const [],
    this.displayScore,
    this.manglikHouses = const [],
    this.manglikReferences = const [],
    this.manglikCancellations = const [],
    this.cancelManglikIfBoth = true,
  });

  /// Enabled Nadi dosha cancellation rules
  List<String> nadiCancellations;

  /// Enabled Bhakoot dosha cancellation rules
  List<String> bhakootCancellations;

  /// Which score `points`/`total` show for a cancelled Nadi/Bhakoot dosha
  MatchingSettingsDisplayScoreEnum? displayScore;

  List<int> manglikHouses;

  List<MatchingSettingsManglikReferencesEnum> manglikReferences;

  /// Enabled per-chart Manglik cancellation rules
  List<String> manglikCancellations;

  bool cancelManglikIfBoth;

  @override
  bool operator ==(Object other) => identical(this, other) || other is MatchingSettings &&
    _deepEquality.equals(other.nadiCancellations, nadiCancellations) &&
    _deepEquality.equals(other.bhakootCancellations, bhakootCancellations) &&
    other.displayScore == displayScore &&
    _deepEquality.equals(other.manglikHouses, manglikHouses) &&
    _deepEquality.equals(other.manglikReferences, manglikReferences) &&
    _deepEquality.equals(other.manglikCancellations, manglikCancellations) &&
    other.cancelManglikIfBoth == cancelManglikIfBoth;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (nadiCancellations.hashCode) +
    (bhakootCancellations.hashCode) +
    (displayScore == null ? 0 : displayScore!.hashCode) +
    (manglikHouses.hashCode) +
    (manglikReferences.hashCode) +
    (manglikCancellations.hashCode) +
    (cancelManglikIfBoth.hashCode);

  @override
  String toString() => 'MatchingSettings[nadiCancellations=$nadiCancellations, bhakootCancellations=$bhakootCancellations, displayScore=$displayScore, manglikHouses=$manglikHouses, manglikReferences=$manglikReferences, manglikCancellations=$manglikCancellations, cancelManglikIfBoth=$cancelManglikIfBoth]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'nadi_cancellations'] = this.nadiCancellations;
      json[r'bhakoot_cancellations'] = this.bhakootCancellations;
    if (this.displayScore != null) {
      json[r'display_score'] = this.displayScore;
    } else {
      json[r'display_score'] = null;
    }
      json[r'manglik_houses'] = this.manglikHouses;
      json[r'manglik_references'] = this.manglikReferences;
      json[r'manglik_cancellations'] = this.manglikCancellations;
      json[r'cancel_manglik_if_both'] = this.cancelManglikIfBoth;
    return json;
  }

  /// Returns a new [MatchingSettings] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static MatchingSettings? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "MatchingSettings[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "MatchingSettings[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return MatchingSettings(
        nadiCancellations: json[r'nadi_cancellations'] is Iterable
            ? (json[r'nadi_cancellations'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        bhakootCancellations: json[r'bhakoot_cancellations'] is Iterable
            ? (json[r'bhakoot_cancellations'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        displayScore: MatchingSettingsDisplayScoreEnum.fromJson(json[r'display_score']),
        manglikHouses: json[r'manglik_houses'] is Iterable
            ? (json[r'manglik_houses'] as Iterable).cast<int>().toList(growable: false)
            : const [],
        manglikReferences: MatchingSettingsManglikReferencesEnum.listFromJson(json[r'manglik_references']),
        manglikCancellations: json[r'manglik_cancellations'] is Iterable
            ? (json[r'manglik_cancellations'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        cancelManglikIfBoth: mapValueOfType<bool>(json, r'cancel_manglik_if_both') ?? true,
      );
    }
    return null;
  }

  static List<MatchingSettings> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <MatchingSettings>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = MatchingSettings.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, MatchingSettings> mapFromJson(dynamic json) {
    final map = <String, MatchingSettings>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = MatchingSettings.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of MatchingSettings-objects as value to a dart map
  static Map<String, List<MatchingSettings>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<MatchingSettings>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = MatchingSettings.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
  };
}

/// Which score `points`/`total` show for a cancelled Nadi/Bhakoot dosha
class MatchingSettingsDisplayScoreEnum {
  /// Instantiate a new enum with the provided [value].
  const MatchingSettingsDisplayScoreEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const raw = MatchingSettingsDisplayScoreEnum._(r'raw');
  static const afterCancellation = MatchingSettingsDisplayScoreEnum._(r'after_cancellation');

  /// List of all possible values in this [enum][MatchingSettingsDisplayScoreEnum].
  static const values = <MatchingSettingsDisplayScoreEnum>[
    raw,
    afterCancellation,
  ];

  static MatchingSettingsDisplayScoreEnum? fromJson(dynamic value) => MatchingSettingsDisplayScoreEnumTypeTransformer().decode(value);

  static List<MatchingSettingsDisplayScoreEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <MatchingSettingsDisplayScoreEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = MatchingSettingsDisplayScoreEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [MatchingSettingsDisplayScoreEnum] to String,
/// and [decode] dynamic data back to [MatchingSettingsDisplayScoreEnum].
class MatchingSettingsDisplayScoreEnumTypeTransformer {
  factory MatchingSettingsDisplayScoreEnumTypeTransformer() => _instance ??= const MatchingSettingsDisplayScoreEnumTypeTransformer._();

  const MatchingSettingsDisplayScoreEnumTypeTransformer._();

  String encode(MatchingSettingsDisplayScoreEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a MatchingSettingsDisplayScoreEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  MatchingSettingsDisplayScoreEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'raw': return MatchingSettingsDisplayScoreEnum.raw;
        case r'after_cancellation': return MatchingSettingsDisplayScoreEnum.afterCancellation;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [MatchingSettingsDisplayScoreEnumTypeTransformer] instance.
  static MatchingSettingsDisplayScoreEnumTypeTransformer? _instance;
}



class MatchingSettingsManglikReferencesEnum {
  /// Instantiate a new enum with the provided [value].
  const MatchingSettingsManglikReferencesEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const lagna = MatchingSettingsManglikReferencesEnum._(r'lagna');
  static const moon = MatchingSettingsManglikReferencesEnum._(r'moon');
  static const venus = MatchingSettingsManglikReferencesEnum._(r'venus');

  /// List of all possible values in this [enum][MatchingSettingsManglikReferencesEnum].
  static const values = <MatchingSettingsManglikReferencesEnum>[
    lagna,
    moon,
    venus,
  ];

  static MatchingSettingsManglikReferencesEnum? fromJson(dynamic value) => MatchingSettingsManglikReferencesEnumTypeTransformer().decode(value);

  static List<MatchingSettingsManglikReferencesEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <MatchingSettingsManglikReferencesEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = MatchingSettingsManglikReferencesEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [MatchingSettingsManglikReferencesEnum] to String,
/// and [decode] dynamic data back to [MatchingSettingsManglikReferencesEnum].
class MatchingSettingsManglikReferencesEnumTypeTransformer {
  factory MatchingSettingsManglikReferencesEnumTypeTransformer() => _instance ??= const MatchingSettingsManglikReferencesEnumTypeTransformer._();

  const MatchingSettingsManglikReferencesEnumTypeTransformer._();

  String encode(MatchingSettingsManglikReferencesEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a MatchingSettingsManglikReferencesEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  MatchingSettingsManglikReferencesEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'lagna': return MatchingSettingsManglikReferencesEnum.lagna;
        case r'moon': return MatchingSettingsManglikReferencesEnum.moon;
        case r'venus': return MatchingSettingsManglikReferencesEnum.venus;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [MatchingSettingsManglikReferencesEnumTypeTransformer] instance.
  static MatchingSettingsManglikReferencesEnumTypeTransformer? _instance;
}


