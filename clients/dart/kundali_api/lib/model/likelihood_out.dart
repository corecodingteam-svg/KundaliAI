//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class LikelihoodOut {
  /// Returns a new [LikelihoodOut] instance.
  LikelihoodOut({
    required this.label,
    required this.text,
  });

  LikelihoodOutLabelEnum label;

  String text;

  @override
  bool operator ==(Object other) => identical(this, other) || other is LikelihoodOut &&
    other.label == label &&
    other.text == text;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (label.hashCode) +
    (text.hashCode);

  @override
  String toString() => 'LikelihoodOut[label=$label, text=$text]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'label'] = this.label;
      json[r'text'] = this.text;
    return json;
  }

  /// Returns a new [LikelihoodOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static LikelihoodOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "LikelihoodOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "LikelihoodOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return LikelihoodOut(
        label: LikelihoodOutLabelEnum.fromJson(json[r'label'])!,
        text: mapValueOfType<String>(json, r'text')!,
      );
    }
    return null;
  }

  static List<LikelihoodOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LikelihoodOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LikelihoodOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, LikelihoodOut> mapFromJson(dynamic json) {
    final map = <String, LikelihoodOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = LikelihoodOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of LikelihoodOut-objects as value to a dart map
  static Map<String, List<LikelihoodOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<LikelihoodOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = LikelihoodOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'label',
    'text',
  };
}


class LikelihoodOutLabelEnum {
  /// Instantiate a new enum with the provided [value].
  const LikelihoodOutLabelEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const strong = LikelihoodOutLabelEnum._(r'strong');
  static const moderate = LikelihoodOutLabelEnum._(r'moderate');
  static const weak = LikelihoodOutLabelEnum._(r'weak');

  /// List of all possible values in this [enum][LikelihoodOutLabelEnum].
  static const values = <LikelihoodOutLabelEnum>[
    strong,
    moderate,
    weak,
  ];

  static LikelihoodOutLabelEnum? fromJson(dynamic value) => LikelihoodOutLabelEnumTypeTransformer().decode(value);

  static List<LikelihoodOutLabelEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LikelihoodOutLabelEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LikelihoodOutLabelEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [LikelihoodOutLabelEnum] to String,
/// and [decode] dynamic data back to [LikelihoodOutLabelEnum].
class LikelihoodOutLabelEnumTypeTransformer {
  factory LikelihoodOutLabelEnumTypeTransformer() => _instance ??= const LikelihoodOutLabelEnumTypeTransformer._();

  const LikelihoodOutLabelEnumTypeTransformer._();

  String encode(LikelihoodOutLabelEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a LikelihoodOutLabelEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  LikelihoodOutLabelEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'strong': return LikelihoodOutLabelEnum.strong;
        case r'moderate': return LikelihoodOutLabelEnum.moderate;
        case r'weak': return LikelihoodOutLabelEnum.weak;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [LikelihoodOutLabelEnumTypeTransformer] instance.
  static LikelihoodOutLabelEnumTypeTransformer? _instance;
}


