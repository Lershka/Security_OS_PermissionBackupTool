import argparse
from core.serializer import PermissionSerializer
from core.deserializer import PermissionDeserializer
from gui.app import run_gui


def main():
    parser = argparse.ArgumentParser(description='Permission Backup Tool')
    parser.add_argument('--serialize', action='store_true', help='Serialize file/directory')
    parser.add_argument('--deserialize', action='store_true', help='Deserialize file')
    parser.add_argument('--input', type=str, help='Input path')
    parser.add_argument('--output', type=str, help='Output path')
    parser.add_argument('--gui', action='store_true', help='Launch GUI')

    args = parser.parse_args()

    if args.gui:
        run_gui()
    elif args.serialize:
        serializer = PermissionSerializer()
        serializer.serialize(args.input, args.output)
        print(f"Successfully serialized {args.input} to {args.output}")
    elif args.deserialize:
        deserializer = PermissionDeserializer()
        deserializer.deserialize(args.input, args.output)
        print(f"Successfully deserialized {args.input} to {args.output}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()