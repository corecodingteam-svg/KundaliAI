//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class VargaMethods {
  /// Returns a new [VargaMethods] instance.
  VargaMethods({
    this.d2,
    this.d3,
    this.d30,
  });

  VargaMethodsD2Enum? d2;

  VargaMethodsD3Enum? d3;

  VargaMethodsD30Enum? d30;

  @override
  bool operator ==(Object other) => identical(this, other) || other is VargaMethods &&
    other.d2 == d2 &&
    other.d3 == d3 &&
    other.d30 == d30;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (d2 == null ? 0 : d2!.hashCode) +
    (d3 == null ? 0 : d3!.hashCode) +
    (d30 == null ? 0 : d30!.hashCode);

  @override
  String toString() => 'VargaMethods[d2=$d2, d3=$d3, d30=$d30]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
    if (this.d2 != null) {
      json[r'd2'] = this.d2;
    } else {
      json[r'd2'] = null;
    }
    if (this.d3 != null) {
      json[r'd3'] = this.d3;
    } else {
      json[r'd3'] = null;
    }
    if (this.d30 != null) {
      json[r'd30'] = this.d30;
    } else {
      json[r'd30'] = null;
    }
    return json;
  }

  /// Returns a new [VargaMethods] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static VargaMethods? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "VargaMethods[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "VargaMethods[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return VargaMethods(
        d2: VargaMethodsD2Enum.fromJson(json[r'd2']),
        d3: VargaMethodsD3Enum.fromJson(json[r'd3']),
        d30: VargaMethodsD30Enum.fromJson(json[r'd30']),
      );
    }
    return null;
  }

  static List<VargaMethods> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <VargaMethods>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = VargaMethods.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, VargaMethods> mapFromJson(dynamic json) {
    final map = <String, VargaMethods>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = VargaMethods.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of VargaMethods-objects as value to a dart map
  static Map<String, List<VargaMethods>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<VargaMethods>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = VargaMethods.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
  };
}


class VargaMethodsD2Enum {
  /// Instantiate a new enum with the provided [value].
  const VargaMethodsD2Enum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const parashari = VargaMethodsD2Enum._(r'parashari');
  static const parivritti = VargaMethodsD2Enum._(r'parivritti');

  /// List of all possible values in this [enum][VargaMethodsD2Enum].
  static const values = <VargaMethodsD2Enum>[
    parashari,
    parivritti,
  ];

  static VargaMethodsD2Enum? fromJson(dynamic value) => VargaMethodsD2EnumTypeTransformer().decode(value);

  static List<VargaMethodsD2Enum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <VargaMethodsD2Enum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = VargaMethodsD2Enum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [VargaMethodsD2Enum] to String,
/// and [decode] dynamic data back to [VargaMethodsD2Enum].
class VargaMethodsD2EnumTypeTransformer {
  factory VargaMethodsD2EnumTypeTransformer() => _instance ??= const VargaMethodsD2EnumTypeTransformer._();

  const VargaMethodsD2EnumTypeTransformer._();

  String encode(VargaMethodsD2Enum data) => data.value;

  /// Decodes a [dynamic value][data] to a VargaMethodsD2Enum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  VargaMethodsD2Enum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'parashari': return VargaMethodsD2Enum.parashari;
        case r'parivritti': return VargaMethodsD2Enum.parivritti;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [VargaMethodsD2EnumTypeTransformer] instance.
  static VargaMethodsD2EnumTypeTransformer? _instance;
}



class VargaMethodsD3Enum {
  /// Instantiate a new enum with the provided [value].
  const VargaMethodsD3Enum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const parashari = VargaMethodsD3Enum._(r'parashari');
  static const parivritti = VargaMethodsD3Enum._(r'parivritti');

  /// List of all possible values in this [enum][VargaMethodsD3Enum].
  static const values = <VargaMethodsD3Enum>[
    parashari,
    parivritti,
  ];

  static VargaMethodsD3Enum? fromJson(dynamic value) => VargaMethodsD3EnumTypeTransformer().decode(value);

  static List<VargaMethodsD3Enum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <VargaMethodsD3Enum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = VargaMethodsD3Enum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [VargaMethodsD3Enum] to String,
/// and [decode] dynamic data back to [VargaMethodsD3Enum].
class VargaMethodsD3EnumTypeTransformer {
  factory VargaMethodsD3EnumTypeTransformer() => _instance ??= const VargaMethodsD3EnumTypeTransformer._();

  const VargaMethodsD3EnumTypeTransformer._();

  String encode(VargaMethodsD3Enum data) => data.value;

  /// Decodes a [dynamic value][data] to a VargaMethodsD3Enum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  VargaMethodsD3Enum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'parashari': return VargaMethodsD3Enum.parashari;
        case r'parivritti': return VargaMethodsD3Enum.parivritti;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [VargaMethodsD3EnumTypeTransformer] instance.
  static VargaMethodsD3EnumTypeTransformer? _instance;
}



class VargaMethodsD30Enum {
  /// Instantiate a new enum with the provided [value].
  const VargaMethodsD30Enum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const parashari = VargaMethodsD30Enum._(r'parashari');
  static const parivritti = VargaMethodsD30Enum._(r'parivritti');

  /// List of all possible values in this [enum][VargaMethodsD30Enum].
  static const values = <VargaMethodsD30Enum>[
    parashari,
    parivritti,
  ];

  static VargaMethodsD30Enum? fromJson(dynamic value) => VargaMethodsD30EnumTypeTransformer().decode(value);

  static List<VargaMethodsD30Enum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <VargaMethodsD30Enum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = VargaMethodsD30Enum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [VargaMethodsD30Enum] to String,
/// and [decode] dynamic data back to [VargaMethodsD30Enum].
class VargaMethodsD30EnumTypeTransformer {
  factory VargaMethodsD30EnumTypeTransformer() => _instance ??= const VargaMethodsD30EnumTypeTransformer._();

  const VargaMethodsD30EnumTypeTransformer._();

  String encode(VargaMethodsD30Enum data) => data.value;

  /// Decodes a [dynamic value][data] to a VargaMethodsD30Enum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  VargaMethodsD30Enum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'parashari': return VargaMethodsD30Enum.parashari;
        case r'parivritti': return VargaMethodsD30Enum.parivritti;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [VargaMethodsD30EnumTypeTransformer] instance.
  static VargaMethodsD30EnumTypeTransformer? _instance;
}


