//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ChartSettings {
  /// Returns a new [ChartSettings] instance.
  ChartSettings({
    this.ayanamsa,
    this.houseSystem,
    this.nodeType,
    this.includeOuterPlanets = false,
    this.nodeAspects = const [],
    this.nodeExaltation,
  });

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  Ayanamsa? ayanamsa;

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  HouseSystem? houseSystem;

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  NodeType? nodeType;

  bool includeOuterPlanets;

  /// Sign aspects of Rahu/Ketu, counted inclusively
  List<int> nodeAspects;

  /// Rahu exalted in Taurus (Ketu Scorpio) or Gemini (Ketu Sagittarius)
  ChartSettingsNodeExaltationEnum? nodeExaltation;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ChartSettings &&
    other.ayanamsa == ayanamsa &&
    other.houseSystem == houseSystem &&
    other.nodeType == nodeType &&
    other.includeOuterPlanets == includeOuterPlanets &&
    _deepEquality.equals(other.nodeAspects, nodeAspects) &&
    other.nodeExaltation == nodeExaltation;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (ayanamsa == null ? 0 : ayanamsa!.hashCode) +
    (houseSystem == null ? 0 : houseSystem!.hashCode) +
    (nodeType == null ? 0 : nodeType!.hashCode) +
    (includeOuterPlanets.hashCode) +
    (nodeAspects.hashCode) +
    (nodeExaltation == null ? 0 : nodeExaltation!.hashCode);

  @override
  String toString() => 'ChartSettings[ayanamsa=$ayanamsa, houseSystem=$houseSystem, nodeType=$nodeType, includeOuterPlanets=$includeOuterPlanets, nodeAspects=$nodeAspects, nodeExaltation=$nodeExaltation]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
    if (this.ayanamsa != null) {
      json[r'ayanamsa'] = this.ayanamsa;
    } else {
      json[r'ayanamsa'] = null;
    }
    if (this.houseSystem != null) {
      json[r'house_system'] = this.houseSystem;
    } else {
      json[r'house_system'] = null;
    }
    if (this.nodeType != null) {
      json[r'node_type'] = this.nodeType;
    } else {
      json[r'node_type'] = null;
    }
      json[r'include_outer_planets'] = this.includeOuterPlanets;
      json[r'node_aspects'] = this.nodeAspects;
    if (this.nodeExaltation != null) {
      json[r'node_exaltation'] = this.nodeExaltation;
    } else {
      json[r'node_exaltation'] = null;
    }
    return json;
  }

  /// Returns a new [ChartSettings] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ChartSettings? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ChartSettings[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ChartSettings[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ChartSettings(
        ayanamsa: Ayanamsa.fromJson(json[r'ayanamsa']),
        houseSystem: HouseSystem.fromJson(json[r'house_system']),
        nodeType: NodeType.fromJson(json[r'node_type']),
        includeOuterPlanets: mapValueOfType<bool>(json, r'include_outer_planets') ?? false,
        nodeAspects: json[r'node_aspects'] is Iterable
            ? (json[r'node_aspects'] as Iterable).cast<int>().toList(growable: false)
            : const [],
        nodeExaltation: ChartSettingsNodeExaltationEnum.fromJson(json[r'node_exaltation']),
      );
    }
    return null;
  }

  static List<ChartSettings> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ChartSettings>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ChartSettings.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ChartSettings> mapFromJson(dynamic json) {
    final map = <String, ChartSettings>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ChartSettings.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ChartSettings-objects as value to a dart map
  static Map<String, List<ChartSettings>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ChartSettings>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ChartSettings.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
  };
}

/// Rahu exalted in Taurus (Ketu Scorpio) or Gemini (Ketu Sagittarius)
class ChartSettingsNodeExaltationEnum {
  /// Instantiate a new enum with the provided [value].
  const ChartSettingsNodeExaltationEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const none = ChartSettingsNodeExaltationEnum._(r'none');
  static const taurus = ChartSettingsNodeExaltationEnum._(r'taurus');
  static const gemini = ChartSettingsNodeExaltationEnum._(r'gemini');

  /// List of all possible values in this [enum][ChartSettingsNodeExaltationEnum].
  static const values = <ChartSettingsNodeExaltationEnum>[
    none,
    taurus,
    gemini,
  ];

  static ChartSettingsNodeExaltationEnum? fromJson(dynamic value) => ChartSettingsNodeExaltationEnumTypeTransformer().decode(value);

  static List<ChartSettingsNodeExaltationEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ChartSettingsNodeExaltationEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ChartSettingsNodeExaltationEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ChartSettingsNodeExaltationEnum] to String,
/// and [decode] dynamic data back to [ChartSettingsNodeExaltationEnum].
class ChartSettingsNodeExaltationEnumTypeTransformer {
  factory ChartSettingsNodeExaltationEnumTypeTransformer() => _instance ??= const ChartSettingsNodeExaltationEnumTypeTransformer._();

  const ChartSettingsNodeExaltationEnumTypeTransformer._();

  String encode(ChartSettingsNodeExaltationEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ChartSettingsNodeExaltationEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ChartSettingsNodeExaltationEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'none': return ChartSettingsNodeExaltationEnum.none;
        case r'taurus': return ChartSettingsNodeExaltationEnum.taurus;
        case r'gemini': return ChartSettingsNodeExaltationEnum.gemini;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ChartSettingsNodeExaltationEnumTypeTransformer] instance.
  static ChartSettingsNodeExaltationEnumTypeTransformer? _instance;
}


